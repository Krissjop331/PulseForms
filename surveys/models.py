# surveys/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone

class SurveyCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название")
    description = models.TextField(blank=True, verbose_name="Описание")
    color = models.CharField(max_length=20, default="#3B82F6", verbose_name="Цвет")
    
    class Meta:
        verbose_name = "Категория опроса"
        verbose_name_plural = "Категории опросов"
    
    def __str__(self):
        return self.name

class Survey(models.Model):
    PRIVACY_CHOICES = [
        ('public', 'Публичный'),
        ('private', 'Приватный'),
        ('restricted', 'Ограниченный'),
    ]
    
    RESPONSE_TYPE = [
        ('once', 'Только один раз'),
        ('daily', 'Раз в день'),
        ('weekly', 'Раз в неделю'),
        ('unlimited', 'Без ограничений'),
    ]
    
    title = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(blank=True, verbose_name="Описание")
    category = models.ForeignKey(SurveyCategory, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Категория")
    
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    privacy = models.CharField(max_length=20, choices=PRIVACY_CHOICES, default='public', verbose_name="Конфиденциальность")
    response_type = models.CharField(max_length=20, choices=RESPONSE_TYPE, default='once', verbose_name="Тип ответа")
    
    start_date = models.DateTimeField(null=True, blank=True, verbose_name="Дата начала")
    end_date = models.DateTimeField(null=True, blank=True, verbose_name="Дата окончания")
    
    required_role = models.ForeignKey('accounts.Role', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Требуемая роль")
    allowed_users = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name='allowed_surveys', verbose_name="Разрешенные пользователи")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='created_surveys', verbose_name="Создал", null=True, blank=True)
    
    max_responses = models.PositiveIntegerField(null=True, blank=True, verbose_name="Максимум ответов")
    time_limit = models.PositiveIntegerField(null=True, blank=True, verbose_name="Лимит времени (минуты)")
    
    randomize_questions = models.BooleanField(default=False, verbose_name="Случайный порядок вопросов")
    allow_back = models.BooleanField(default=True, verbose_name="Разрешить возврат")
    
    class Meta:
        verbose_name = "Опрос"
        verbose_name_plural = "Опросы"
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    def is_available_for_user(self, user):
        """Проверка доступности опроса для пользователя"""
        if not self.is_active:
            return False
            
        if self.start_date and timezone.now() < self.start_date:
            return False
            
        if self.end_date and timezone.now() > self.end_date:
            return False
            
        if self.privacy == 'private':
            return user in self.allowed_users.all()
            
        if self.privacy == 'restricted' and self.required_role:
            return user.role == self.required_role
            
        return True
    
    def can_user_respond(self, user):
        """Проверка возможности ответа пользователя"""
        if not self.is_available_for_user(user):
            return False
            
        responses = Response.objects.filter(user=user, survey=self, is_draft=False)
        
        if self.response_type == 'once' and responses.exists():
            return False
            
        if self.response_type == 'daily':
            today = timezone.now().date()
            if responses.filter(submitted_at__date=today).exists():
                return False
                
        if self.response_type == 'weekly':
            week_start = timezone.now() - timezone.timedelta(days=7)
            if responses.filter(submitted_at__gte=week_start).exists():
                return False
                
        if self.max_responses and self.response_set.count() >= self.max_responses:
            return False
            
        return True
    
    def has_user_responded(self, user):
        """Проверка, отвечал ли пользователь на опрос"""
        return Response.objects.filter(user=user, survey=self, is_draft=False).exists()

class QuestionGroup(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='question_groups', verbose_name="Опрос")
    title = models.CharField(max_length=255, verbose_name="Название группы")
    description = models.TextField(blank=True, verbose_name="Описание")
    order = models.IntegerField(default=0, verbose_name="Порядок")
    
    class Meta:
        verbose_name = "Группа вопросов"
        verbose_name_plural = "Группы вопросов"
        ordering = ['order']
    
    def __str__(self):
        return f"{self.survey.title} - {self.title}"

class Question(models.Model):
    QUESTION_TYPES = [
        ('text', 'Текстовый ответ'),
        ('single', 'Одиночный выбор'),
        ('multiple', 'Множественный выбор'),
        ('scale', 'Шкала'),
        ('date', 'Дата'),
        ('email', 'Email'),
        ('number', 'Число'),
        ('file', 'Файл'),
    ]
    
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, verbose_name="Опрос")
    group = models.ForeignKey(QuestionGroup, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Группа")
    text = models.CharField(max_length=1024, verbose_name="Текст вопроса")
    help_text = models.CharField(max_length=255, blank=True, verbose_name="Подсказка")
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES, verbose_name="Тип вопроса")
    is_required = models.BooleanField(default=False, verbose_name="Обязательный")
    order = models.IntegerField(default=0, verbose_name="Порядок")
    
    # Настройки для разных типов вопросов
    min_length = models.IntegerField(null=True, blank=True, verbose_name="Минимальная длина")
    max_length = models.IntegerField(null=True, blank=True, verbose_name="Максимальная длина")
    min_value = models.FloatField(null=True, blank=True, verbose_name="Минимальное значение")
    max_value = models.FloatField(null=True, blank=True, verbose_name="Максимальное значение")
    
    # Условная логика
    depends_on = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, 
                                 related_name='dependent_questions', verbose_name="Зависит от вопроса")
    show_when_choice = models.ForeignKey('Choice', on_delete=models.SET_NULL, null=True, blank=True, 
                                       related_name='trigger_questions', verbose_name="Показать при выборе")
    
    class Meta:
        verbose_name = "Вопрос"
        verbose_name_plural = "Вопросы"
        ordering = ['order']
    
    def __str__(self):
        return self.text

class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices', verbose_name="Вопрос")
    text = models.CharField(max_length=255, verbose_name="Текст варианта")
    order = models.IntegerField(default=0, verbose_name="Порядок")
    value = models.IntegerField(null=True, blank=True, verbose_name="Значение (для шкалы)")
    
    class Meta:
        verbose_name = "Вариант ответа"
        verbose_name_plural = "Варианты ответов"
        ordering = ['order']
    
    def __str__(self):
        return self.text

class Response(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Пользователь")
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, verbose_name="Опрос")
    started_at = models.DateTimeField(auto_now_add=True, verbose_name="Время начала")
    submitted_at = models.DateTimeField(null=True, blank=True, verbose_name="Время отправки")
    is_draft = models.BooleanField(default=True, verbose_name="Черновик")
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name="IP адрес")
    
    class Meta:
        verbose_name = "Ответ на опрос"
        verbose_name_plural = "Ответы на опросы"
        ordering = ['-submitted_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.survey.title}"

class Answer(models.Model):
    response = models.ForeignKey(Response, on_delete=models.CASCADE, verbose_name="Ответ на опрос")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name="Вопрос")
    choice = models.ForeignKey(Choice, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Выбранный вариант")
    text_answer = models.TextField(blank=True, null=True, verbose_name="Текстовый ответ")
    number_answer = models.FloatField(null=True, blank=True, verbose_name="Числовой ответ")
    date_answer = models.DateField(null=True, blank=True, verbose_name="Дата")
    file_answer = models.FileField(upload_to='survey_files/', null=True, blank=True, verbose_name="Файл")
    
    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"
    
    def __str__(self):
        if self.choice:
            return f"{self.question.text}: {self.choice.text}"
        elif self.text_answer:
            return f"{self.question.text}: {self.text_answer[:50]}"
        else:
            return f"{self.question.text}: (нет ответа)"