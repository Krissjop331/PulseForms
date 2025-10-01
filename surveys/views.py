# surveys/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.db.models import Count
from .models import Survey, Question, Response, Answer, Choice, SurveyCategory, QuestionGroup
from .forms import SurveyForm

@login_required
def survey_list(request):
    """Отображение списка всех опросов с фильтрацией."""
    category_id = request.GET.get('category')
    search_query = request.GET.get('q', '')
    
    surveys = Survey.objects.all()
    
    if category_id:
        surveys = surveys.filter(category_id=category_id)
    
    if search_query:
        surveys = surveys.filter(title__icontains=search_query)
    
    # Фильтрация по доступности для пользователя
    available_surveys = []
    for survey in surveys:
        survey.user_can_respond = survey.can_user_respond(request.user)
        survey.user_has_responded = survey.has_user_responded(request.user)
        survey.response_count = survey.response_set.count()
        available_surveys.append(survey)
    
    categories = SurveyCategory.objects.all()
    
    context = {
        'surveys': available_surveys,
        'categories': categories,
        'current_category': category_id,
        'search_query': search_query,
        'now': timezone.now(),
    }
    return render(request, 'survey_list.html', context)

@login_required
def survey_detail(request, survey_id):
    """Отображение и обработка конкретного опроса."""
    survey = get_object_or_404(Survey, id=survey_id)
    
    # Проверка доступа
    if not survey.is_available_for_user(request.user):
        messages.error(request, "Этот опрос недоступен для вас")
        return redirect('survey_list')
    
    # Проверка возможности ответа
    if not survey.can_user_respond(request.user):
        if survey.response_type == 'once':
            messages.warning(request, "Вы уже проходили этот опрос")
        elif survey.response_type == 'daily':
            messages.warning(request, "Вы уже проходили этот опрос сегодня")
        elif survey.response_type == 'weekly':
            messages.warning(request, "Вы уже проходили этот опрос на этой неделе")
        elif survey.end_date and survey.end_date <= timezone.now():
            messages.warning(request, "Срок прохождения опроса истек")
        elif survey.max_responses and survey.response_set.count() >= survey.max_responses:
            messages.warning(request, "Достигнут лимит ответов на этот опрос")
        
        return redirect('survey_result', survey_id=survey.id)
    
    # Получение вопросов
    questions = survey.question_set.all().order_by('order')
    
    # Проверка на вопросы без вариантов
    for question in questions:
        if question.question_type in ['single', 'multiple', 'scale'] and not question.choices.exists():
            messages.warning(request, f"Вопрос '{question.text}' не имеет вариантов ответа. Пожалуйста, сообщите администратору.")
    
    if request.method == 'POST':
        form = SurveyForm(request.POST, request.FILES, questions=questions)
        
        # Проверка обязательных вопросов
        validation_errors = []
        for question in questions:
            if question.is_required:
                field_name = f"question_{question.id}"
                answer = form.data.get(field_name)
                
                if not answer:
                    validation_errors.append(f"Вопрос '{question.text}' обязателен для ответа")
                elif question.question_type == 'text' and question.min_length and len(answer) < question.min_length:
                    validation_errors.append(f"Ответ на вопрос '{question.text}' должен содержать минимум {question.min_length} символов")
                elif question.question_type == 'number':
                    try:
                        numeric_answer = float(answer)
                        if question.min_value is not None and numeric_answer < question.min_value:
                            validation_errors.append(f"Значение для вопроса '{question.text}' не может быть меньше {question.min_value}")
                        if question.max_value is not None and numeric_answer > question.max_value:
                            validation_errors.append(f"Значение для вопроса '{question.text}' не может быть больше {question.max_value}")
                    except ValueError:
                        validation_errors.append(f"Значение для вопроса '{question.text}' должно быть числом")
                
        if validation_errors:
            for error in validation_errors:
                messages.error(request, error)
        else:
            if form.is_valid():
                response = Response.objects.create(
                    user=request.user,
                    survey=survey,
                    ip_address=request.META.get('REMOTE_ADDR'),
                    is_draft=False,
                    submitted_at=timezone.now()
                )
                
                for question in questions:
                    field_name = f"question_{question.id}"
                    answer = form.cleaned_data.get(field_name)
                    
                    if answer:
                        if question.question_type == 'text':
                            Answer.objects.create(response=response, question=question, text_answer=answer)
                        elif question.question_type == 'single':
                            Answer.objects.create(response=response, question=question, choice=answer)
                        elif question.question_type == 'multiple':
                            for choice in answer:
                                Answer.objects.create(response=response, question=question, choice=choice)
                        elif question.question_type == 'scale':
                            Answer.objects.create(response=response, question=question, choice=answer)
                        elif question.question_type == 'date':
                            Answer.objects.create(response=response, question=question, date_answer=answer)
                        elif question.question_type == 'email':
                            Answer.objects.create(response=response, question=question, text_answer=answer)
                        elif question.question_type == 'number':
                            Answer.objects.create(response=response, question=question, number_answer=answer)
                        elif question.question_type == 'file':
                            Answer.objects.create(response=response, question=question, file_answer=answer)
                
                messages.success(request, "Ваши ответы успешно сохранены!")
                return redirect('survey_result', survey_id=survey.id)
    else:
        form = SurveyForm(questions=questions)
    
    return render(request, 'survey_detail.html', {
        'survey': survey,
        'form': form,
        'questions': questions,
        'now': timezone.now()
    })

@login_required
def survey_result(request, survey_id):
    """Отображение результатов опроса."""
    survey = get_object_or_404(Survey, id=survey_id)
    
    # Проверка прав доступа к результатам
    user_response = Response.objects.filter(survey=survey, user=request.user, is_draft=False).first()
    
    if not user_response and not (request.user.is_staff or request.user.is_superuser):
        messages.info(request, "Вам необходимо пройти опрос для просмотра результатов.")
        return redirect('survey_detail', survey_id=survey.id)
    
    # Получение всех ответов
    responses = Response.objects.filter(survey=survey, is_draft=False)
    
    # Статистика
    total_responses = responses.count()
    
    # Анализ ответов по вопросам
    questions_stats = []
    for question in survey.question_set.all().order_by('order'):
        stats = {
            'question': question,
            'total_answers': Answer.objects.filter(question=question, response__in=responses).count(),
            'type': question.question_type
        }
        
        if question.question_type in ['single', 'scale']:
            # Статистика по выбору
            choices = Answer.objects.filter(
                question=question,
                response__in=responses
            ).values_list('choice__text', flat=True)
            
            choice_counts = {}
            for choice in choices:
                choice_counts[choice] = choice_counts.get(choice, 0) + 1
            
            stats['choices'] = choice_counts
            
        elif question.question_type == 'multiple':
            # Статистика для множественного выбора
            choices = Answer.objects.filter(
                question=question,
                response__in=responses
            ).values_list('choice__text', flat=True)
            
            choice_counts = {}
            for choice in choices:
                choice_counts[choice] = choice_counts.get(choice, 0) + 1
            
            stats['choices'] = choice_counts
            
        elif question.question_type == 'number':
            # Числовая статистика
            numbers = Answer.objects.filter(
                question=question,
                response__in=responses
            ).values_list('number_answer', flat=True)
            
            if numbers:
                stats['avg'] = sum(numbers) / len(numbers)
                stats['min'] = min(numbers)
                stats['max'] = max(numbers)
        
        questions_stats.append(stats)
    
    context = {
        'survey': survey,
        'responses': responses,
        'user_response': user_response,
        'total_responses': total_responses,
        'questions_stats': questions_stats,
    }
    
    return render(request, 'survey_result.html', context)

@login_required
def survey_export(request, survey_id):
    """Экспорт результатов опроса в CSV или JSON."""
    survey = get_object_or_404(Survey, id=survey_id)
    
    # Проверка прав доступа
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, "У вас нет прав для экспорта данных")
        return redirect('survey_result', survey_id=survey.id)
    
    import csv
    from django.http import HttpResponse
    import json
    
    format_type = request.GET.get('format', 'csv')
    
    responses = Response.objects.filter(survey=survey, is_draft=False)
    
    if format_type == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="survey_{survey_id}_export.csv"'
        
        writer = csv.writer(response)
        
        # Заголовок
        headers = ['Участник', 'Дата отправки']
        for question in survey.question_set.all().order_by('order'):
            headers.append(f"Q{question.id}: {question.text}")
        
        writer.writerow(headers)
        
        # Данные
        for user_response in responses:
            row = [user_response.user.username, user_response.submitted_at]
            
            for question in survey.question_set.all().order_by('order'):
                answers = Answer.objects.filter(response=user_response, question=question)
                
                if question.question_type == 'multiple':
                    answer_text = '; '.join([ans.choice.text for ans in answers])
                elif question.question_type in ['single', 'scale']:
                    answer_text = answers.first().choice.text if answers.exists() else ''
                elif question.question_type == 'text':
                    answer_text = answers.first().text_answer if answers.exists() else ''
                elif question.question_type == 'number':
                    answer_text = str(answers.first().number_answer) if answers.exists() else ''
                elif question.question_type == 'date':
                    answer_text = str(answers.first().date_answer) if answers.exists() else ''
                elif question.question_type == 'email':
                    answer_text = answers.first().text_answer if answers.exists() else ''
                else:
                    answer_text = ''
                
                row.append(answer_text)
            
            writer.writerow(row)
        
        return response
    
    elif format_type == 'json':
        data = {
            'survey': {
                'id': survey.id,
                'title': survey.title,
                'description': survey.description,
                'total_responses': responses.count()
            },
            'responses': []
        }
        
        for user_response in responses:
            response_data = {
                'user': user_response.user.username,
                'submitted_at': user_response.submitted_at.isoformat(),
                'answers': []
            }
            
            for question in survey.question_set.all().order_by('order'):
                answers = Answer.objects.filter(response=user_response, question=question)
                
                answer_data = {
                    'question_id': question.id,
                    'question_text': question.text,
                    'question_type': question.question_type
                }
                
                if question.question_type == 'multiple':
                    answer_data['answer'] = [ans.choice.text for ans in answers]
                elif question.question_type in ['single', 'scale']:
                    answer_data['answer'] = answers.first().choice.text if answers.exists() else None
                elif question.question_type == 'text':
                    answer_data['answer'] = answers.first().text_answer if answers.exists() else None
                elif question.question_type == 'number':
                    answer_data['answer'] = answers.first().number_answer if answers.exists() else None
                elif question.question_type == 'date':
                    answer_data['answer'] = str(answers.first().date_answer) if answers.exists() else None
                else:
                    answer_data['answer'] = None
                
                response_data['answers'].append(answer_data)
            
            data['responses'].append(response_data)
        
        response = HttpResponse(
            json.dumps(data, indent=2),
            content_type='application/json'
        )
        response['Content-Disposition'] = f'attachment; filename="survey_{survey_id}_export.json"'
        
        return response

@login_required
def save_draft(request, survey_id):
    """Сохранение черновика опроса."""
    if request.method == 'POST':
        survey = get_object_or_404(Survey, id=survey_id)
        
        # Проверка прав доступа
        if not survey.is_available_for_user(request.user):
            return JsonResponse({'error': 'Опрос недоступен'}, status=403)
        
        # Получение или создание черновика
        draft_response, created = Response.objects.get_or_create(
            user=request.user,
            survey=survey,
            is_draft=True,
            defaults={
                'ip_address': request.META.get('REMOTE_ADDR')
            }
        )
        
        # Сохранение ответов
        import json
        data = json.loads(request.body)
        
        for question_id, answer_data in data.items():
            try:
                question = Question.objects.get(id=question_id.replace('question_', ''))
                
                # Удаляем старые ответы
                Answer.objects.filter(response=draft_response, question=question).delete()
                
                # Сохраняем новые ответы
                if question.question_type == 'multiple':
                    for choice_id in answer_data:
                        choice = Choice.objects.get(id=choice_id)
                        Answer.objects.create(
                            response=draft_response,
                            question=question,
                            choice=choice
                        )
                elif question.question_type in ['single', 'scale']:
                    choice = Choice.objects.get(id=answer_data)
                    Answer.objects.create(
                        response=draft_response,
                        question=question,
                        choice=choice
                    )
                elif question.question_type == 'text':
                    Answer.objects.create(
                        response=draft_response,
                        question=question,
                        text_answer=answer_data
                    )
                elif question.question_type == 'number':
                    Answer.objects.create(
                        response=draft_response,
                        question=question,
                        number_answer=answer_data
                    )
                elif question.question_type == 'date':
                    Answer.objects.create(
                        response=draft_response,
                        question=question,
                        date_answer=answer_data
                    )
                elif question.question_type == 'email':
                    Answer.objects.create(
                        response=draft_response,
                        question=question,
                        text_answer=answer_data
                    )
                
            except Exception as e:
                continue
        
        return JsonResponse({'success': True})
    
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def load_draft(request, survey_id):
    """Загрузка сохраненного черновика."""
    survey = get_object_or_404(Survey, id=survey_id)
    
    # Поиск черновика
    draft_response = Response.objects.filter(
        user=request.user,
        survey=survey,
        is_draft=True
    ).first()
    
    if not draft_response:
        return JsonResponse({'error': 'Draft not found'}, status=404)
    
    # Формирование данных черновика
    draft_data = {}
    
    for answer in Answer.objects.filter(response=draft_response):
        question = answer.question
        
        if question.question_type == 'multiple':
            if f"question_{question.id}" not in draft_data:
                draft_data[f"question_{question.id}"] = []
            draft_data[f"question_{question.id}"].append(answer.choice.id)
        elif question.question_type in ['single', 'scale']:
            draft_data[f"question_{question.id}"] = answer.choice.id
        elif question.question_type == 'text':
            draft_data[f"question_{question.id}"] = answer.text_answer
        elif question.question_type == 'number':
            draft_data[f"question_{question.id}"] = answer.number_answer
        elif question.question_type == 'date':
            draft_data[f"question_{question.id}"] = answer.date_answer.isoformat() if answer.date_answer else None
        elif question.question_type == 'email':
            draft_data[f"question_{question.id}"] = answer.text_answer
    
    return JsonResponse(draft_data)


@login_required
def response_detail(request, response_id):
    """Просмотр деталей конкретного ответа."""
    response = get_object_or_404(Response, id=response_id)
    
    # Проверка прав доступа
    if not (request.user.is_staff or request.user.is_superuser or request.user == response.user):
        return JsonResponse({'error': 'Нет прав доступа'}, status=403)
    
    answers = Answer.objects.filter(response=response).select_related('question', 'choice')
    
    # Формирование данных
    response_data = {
        'user': response.user.username,
        'email': response.user.email,
        'submitted_at': response.submitted_at.strftime('%d.%m.%Y %H:%M'),
        'answers': []
    }
    
    for answer in answers:
        question = answer.question
        
        answer_data = {
            'question': question.text,
            'question_type': question.question_type,
            'answer': None
        }
        
        if question.question_type in ['single', 'scale'] and answer.choice:
            answer_data['answer'] = answer.choice.text
        elif question.question_type == 'text' and answer.text_answer:
            answer_data['answer'] = answer.text_answer
        elif question.question_type == 'number' and answer.number_answer is not None:
            answer_data['answer'] = answer.number_answer
        elif question.question_type == 'date' and answer.date_answer:
            answer_data['answer'] = answer.date_answer.strftime('%d.%m.%Y')
        elif question.question_type == 'email' and answer.text_answer:
            answer_data['answer'] = answer.text_answer
        elif question.question_type == 'file' and answer.file_answer:
            answer_data['answer'] = answer.file_answer.url
        
        response_data['answers'].append(answer_data)
    
    return JsonResponse(response_data)