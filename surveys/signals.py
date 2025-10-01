from django.db.models.signals import post_migrate
from django.dispatch import receiver
from django.conf import settings
from django.apps import apps
from .models import Survey, Question, Choice, SurveyCategory, QuestionGroup

@receiver(post_migrate)
def create_initial_data(sender, **kwargs):
    if sender.name == 'surveys':
        # Создание категорий
        print('Creating survey categories...')
        categories = [
            {'name': 'Общие опросы', 'description': 'Общие опросы для всех пользователей', 'color': '#3B82F6'},
            {'name': 'Удовлетворенность', 'description': 'Опросы удовлетворенности сервисом', 'color': '#10B981'},
            {'name': 'Обратная связь', 'description': 'Сбор обратной связи', 'color': '#F59E0B'},
            {'name': 'Внутренние', 'description': 'Внутренние опросы компании', 'color': '#EF4444'},
            {'name': 'Математика', 'description': 'Опросы по математике', 'color': '#FF5733'},
            {'name': 'География', 'description': 'Опросы по географии', 'color': '#C70039'},
            {'name': 'История', 'description': 'Опросы по истории', 'color': '#900C3F'},
        ]
        
        for cat_data in categories:
            category, created = SurveyCategory.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'description': cat_data['description'],
                    'color': cat_data['color']
                }
            )
            if created:
                print(f'Created category: {category.name}')

        # Создание тестового опроса по удовлетворенности
        create_satisfaction_survey()

        # Создание опроса по математике
        create_math_survey()

        # Создание опроса по географии
        create_geography_survey()

        # Создание опроса по истории
        create_history_survey()

def create_satisfaction_survey():
    print('Creating test survey for satisfaction...')
    category = SurveyCategory.objects.get(name='Удовлетворенность')
    
    User = apps.get_model(settings.AUTH_USER_MODEL)
    superuser = User.objects.filter(is_superuser=True).first()
    
    survey, created = Survey.objects.get_or_create(
        title='Опрос удовлетворенности сервисом',
        defaults={
            'description': 'Этот опрос поможет нам улучшить наш сервис на основе вашего опыта',
            'category': category,
            'privacy': 'public',
            'response_type': 'once',
            'is_active': True,
            'created_by': superuser,
            'randomize_questions': False,
            'allow_back': True,
        }
    )

    if created:
        print(f'Created survey: {survey.title}')
        # Добавление вопросов и вариантов ответов...
        # (Существующий код для создания вопросов)

def create_math_survey():
    print('Creating math survey...')
    category = SurveyCategory.objects.get(name='Математика')
    
    survey, created = Survey.objects.get_or_create(
        title='Опрос по математике',
        defaults={
            'description': 'Проверьте свои знания по математике.',
            'category': category,
            'privacy': 'public',
            'response_type': 'once',
            'is_active': True,
        }
    )

    if created:
        print(f'Created survey: {survey.title}')
        
        group = QuestionGroup.objects.create(
            survey=survey,
            title='Математические вопросы',
            description='Проверьте свои знания по математике',
            order=1
        )

        # Вопрос 1
        question1 = Question.objects.create(
            survey=survey,
            group=group,
            text='Сколько будет 2 * 2?',
            question_type='single',
            is_required=True,
            order=1
        )
        Choice.objects.create(question=question1, text='3', order=1)
        Choice.objects.create(question=question1, text='4', order=2)  # Правильный ответ
        Choice.objects.create(question=question1, text='5', order=3)

        # Вопрос 2
        question2 = Question.objects.create(
            survey=survey,
            group=group,
            text='Сколько будет 5 + 7?',
            question_type='single',
            is_required=True,
            order=2
        )
        Choice.objects.create(question=question2, text='11', order=1)  # Правильный ответ
        Choice.objects.create(question=question2, text='12', order=2)
        Choice.objects.create(question=question2, text='13', order=3)

        # Вопрос 3
        question3 = Question.objects.create(
            survey=survey,
            group=group,
            text='Сколько будет 9 - 4?',
            question_type='single',
            is_required=True,
            order=3
        )
        Choice.objects.create(question=question3, text='5', order=1)
        Choice.objects.create(question=question3, text='4', order=2)  # Правильный ответ
        Choice.objects.create(question=question3, text='3', order=3)

def create_geography_survey():
    print('Creating geography survey...')
    category = SurveyCategory.objects.get(name='География')
    
    survey, created = Survey.objects.get_or_create(
        title='Опрос по географии',
        defaults={
            'description': 'Проверьте свои знания по географии.',
            'category': category,
            'privacy': 'public',
            'response_type': 'once',
            'is_active': True,
        }
    )

    if created:
        print(f'Created survey: {survey.title}')
        
        group = QuestionGroup.objects.create(
            survey=survey,
            title='Географические вопросы',
            description='Проверьте свои знания по географии',
            order=1
        )

        # Вопрос 1
        question1 = Question.objects.create(
            survey=survey,
            group=group,
            text='Какой самый большой океан на Земле?',
            question_type='single',
            is_required=True,
            order=1
        )
        Choice.objects.create(question=question1, text='Атлантический', order=1)
        Choice.objects.create(question=question1, text='Тихий', order=2)  # Правильный ответ
        Choice.objects.create(question=question1, text='Индийский', order=3)

        # Вопрос 2
        question2 = Question.objects.create(
            survey=survey,
            group=group,
            text='Какой континент является самым маленьким?',
            question_type='single',
            is_required=True,
            order=2
        )
        Choice.objects.create(question=question2, text='Австралия', order=1)  # Правильный ответ
        Choice.objects.create(question=question2, text='Европа', order=2)
        Choice.objects.create(question=question2, text='Антарктида', order=3)

def create_history_survey():
    print('Creating history survey...')
    category = SurveyCategory.objects.get(name='История')
    
    survey, created = Survey.objects.get_or_create(
        title='Опрос по истории',
        defaults={
            'description': 'Проверьте свои знания по истории.',
            'category': category,
            'privacy': 'public',
            'response_type': 'once',
            'is_active': True,
        }
    )

    if created:
        print(f'Created survey: {survey.title}')
        
        group = QuestionGroup.objects.create(
            survey=survey,
            title='Исторические вопросы',
            description='Проверьте свои знания по истории',
            order=1
        )

        # Вопрос 1
        question1 = Question.objects.create(
            survey=survey,
            group=group,
            text='Кто был первым президентом США?',
            question_type='single',
            is_required=True,
            order=1
        )
        Choice.objects.create(question=question1, text='Авраам Линкольн', order=1)
        Choice.objects.create(question=question1, text='Джордж Вашингтон', order=2)  # Правильный ответ
        Choice.objects.create(question=question1, text='Томас Джефферсон', order=3)

        # Вопрос 2
        question2 = Question.objects.create(
            survey=survey,
            group=group,
            text='В каком году началась Вторая мировая война?',
            question_type='single',
            is_required=True,
            order=2
        )
        Choice.objects.create(question=question2, text='1939', order=1)  # Правильный ответ
        Choice.objects.create(question=question2, text='1941', order=2)
        Choice.objects.create(question=question2, text='1945', order=3)