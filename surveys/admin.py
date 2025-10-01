# surveys/admin.py
from django.contrib import admin
from django.utils.html import format_html
from .models import SurveyCategory, Survey, Question, Choice, Response, Answer, QuestionGroup

@admin.register(SurveyCategory)
class SurveyCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'color_display', 'surveys_count', 'description_short')
    search_fields = ('name', 'description')
    list_filter = ('color',)
    
    def color_display(self, obj):
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 10px; border-radius: 5px;">{}</span>',
            obj.color,
            obj.color
        )
    color_display.short_description = "Цвет"
    
    def surveys_count(self, obj):
        count = obj.survey_set.count()
        return format_html('<span style="font-weight: bold;">{}</span>', count)
    surveys_count.short_description = "Опросов"
    
    def description_short(self, obj):
        if obj.description:
            return obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
        return '-'
    description_short.short_description = "Описание"

class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 1
    fields = ('text', 'value', 'order')
    ordering = ['order']

class QuestionInline(admin.StackedInline):
    model = Question
    extra = 0
    fields = ('text', 'question_type', 'is_required', 'order', 'group')
    ordering = ['order']

@admin.register(Survey)
class SurveyAdmin(admin.ModelAdmin):
    list_display = ('title', 'category_display', 'privacy_display', 'is_active', 'questions_count', 'responses_count', 'created_by', 'created_at')
    list_filter = ('is_active', 'privacy', 'category', 'response_type')
    search_fields = ('title', 'description')
    inlines = [QuestionInline]
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'description', 'category')
        }),
        ('Настройки доступа', {
            'fields': ('privacy', 'is_active', 'response_type', 'start_date', 'end_date'),
        }),
        ('Дополнительные настройки', {
            'fields': ('max_responses', 'time_limit', 'randomize_questions', 'allow_back'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:  # При создании нового опроса
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
    
    def category_display(self, obj):
        if obj.category:
            return format_html(
                '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 5px;">{}</span>',
                obj.category.color,
                obj.category.name
            )
        return '-'
    category_display.short_description = "Категория"
    
    def privacy_display(self, obj):
        colors = {
            'public': ('#10B981', 'Публичный'),
            'private': ('#EF4444', 'Приватный'),
            'restricted': ('#F59E0B', 'Ограниченный')
        }
        color, text = colors.get(obj.privacy, ('#6B7280', obj.privacy))
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            text
        )
    privacy_display.short_description = "Приватность"
    
    def questions_count(self, obj):
        count = obj.question_set.count()
        return format_html('<strong>{}</strong>', count)
    questions_count.short_description = "Вопросов"
    
    def responses_count(self, obj):
        count = obj.response_set.count()
        return format_html('<strong>{}</strong>', count)
    responses_count.short_description = "Ответов"

@admin.register(QuestionGroup)
class QuestionGroupAdmin(admin.ModelAdmin):
    list_display = ('title', 'survey', 'order', 'questions_count')
    list_filter = ('survey',)
    search_fields = ('title',)
    list_editable = ('order',)
    
    def questions_count(self, obj):
        return obj.question_set.count()
    questions_count.short_description = "Вопросов"

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text_preview', 'survey', 'question_type', 'is_required', 'order', 'has_choices', 'choices_count')
    list_filter = ('survey', 'question_type', 'is_required')
    search_fields = ('text',)
    inlines = [ChoiceInline]
    list_editable = ('order',)
    
    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    text_preview.short_description = "Вопрос"
    
    def has_choices(self, obj):
        if obj.question_type in ['single', 'multiple', 'scale']:
            if obj.choices.exists():
                return format_html('<span style="color: green;">✓</span>')
            else:
                return format_html('<span style="color: red;">✗</span>')
        return '-'
    has_choices.short_description = "Варианты"
    
    def choices_count(self, obj):
        if obj.question_type in ['single', 'multiple', 'scale']:
            count = obj.choices.count()
            if count == 0:
                return format_html('<span style="color: red;">0</span>')
            return format_html('<span style="color: green;">{}</span>', count)
        return '-'
    choices_count.short_description = "Кол-во"

@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ('text', 'question_preview', 'value', 'order')
    list_filter = ('question__survey', 'question__question_type')
    search_fields = ('text',)
    list_editable = ('order',)
    
    def question_preview(self, obj):
        return obj.question.text[:40] + '...' if len(obj.question.text) > 40 else obj.question.text
    question_preview.short_description = "Вопрос"

@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ('user', 'survey', 'submitted_at', 'is_draft', 'answers_count')
    list_filter = ('survey', 'is_draft', 'submitted_at')
    search_fields = ('user__username', 'survey__title')
    readonly_fields = ('started_at', 'submitted_at')
    
    def answers_count(self, obj):
        count = obj.answer_set.count()
        return format_html('<strong>{}</strong>', count)
    answers_count.short_description = "Ответов"

@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('response', 'question_preview', 'get_answer', 'answer_type')
    list_filter = ('response__survey', 'question__question_type')
    search_fields = ('text_answer',)
    readonly_fields = ('response', 'question')
    
    def question_preview(self, obj):
        return obj.question.text[:40] + '...' if len(obj.question.text) > 40 else obj.question.text
    question_preview.short_description = "Вопрос"
    
    def get_answer(self, obj):
        if obj.choice:
            return obj.choice.text
        elif obj.text_answer:
            return obj.text_answer[:50] + '...' if len(obj.text_answer) > 50 else obj.text_answer
        elif obj.number_answer:
            return str(obj.number_answer)
        elif obj.date_answer:
            return str(obj.date_answer)
        return 'Нет ответа'
    get_answer.short_description = 'Ответ'
    
    def answer_type(self, obj):
        if obj.choice:
            return "Выбор"
        elif obj.text_answer:
            return "Текст"
        elif obj.number_answer:
            return "Число"
        elif obj.date_answer:
            return "Дата"
        return "Пусто"
    answer_type.short_description = "Тип"