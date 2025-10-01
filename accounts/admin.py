from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import User, Role
from surveys.models import Response

class SurveyResponseInline(admin.TabularInline):
    model = Response
    extra = 0
    verbose_name = "Пройденный опрос"
    verbose_name_plural = "Пройденные опросы"
    can_delete = False
    fields = ('survey', 'submitted_at', 'answers_count')
    readonly_fields = ('survey', 'submitted_at', 'answers_count')
    
    def answers_count(self, obj):
        return obj.answer_set.count()
    answers_count.short_description = "Количество ответов"
    
    def has_add_permission(self, request, obj=None):
        return False

class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ('username', 'email', 'role_display', 'status_display', 'surveys_count', 'created_at_short')
    list_filter = ('role', 'is_active', 'is_staff', 'created_at')
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('username', 'email', 'password'),
            'classes': ('wide',)
        }),
        ('Роль и права', {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser'),
            'classes': ('wide',)
        }),
        ('Временные метки', {
            'fields': ('created_at', 'last_login'),
            'classes': ('collapse', 'wide')
        }),
        ('Дополнительные права', {
            'fields': ('groups', 'user_permissions'),
            'classes': ('collapse', 'wide')
        })
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'role', 'is_active')}
        ),
    )
    
    search_fields = ('username', 'email')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'last_login')
    inlines = [SurveyResponseInline]
    
    def role_display(self, obj):
        colors = {
            'администратор': 'red',
            'учитель': 'blue',
            'студенты': 'green',
            'родители': 'purple',
            'пользователь': 'black',
            'superadmin': 'orange'
        }
        color = colors.get(obj.role.name.lower(), 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.role.name
        )
    role_display.short_description = "Роль"
    
    def status_display(self, obj):
        if obj.is_active:
            if obj.is_staff:
                return format_html('<span style="color: green;">✓ Персонал</span>')
            else:
                return format_html('<span style="color: green;">✓ Активен</span>')
        else:
            return format_html('<span style="color: red;">✗ Неактивен</span>')
    status_display.short_description = "Статус"
    
    def surveys_count(self, obj):
        count = obj.response_set.count()
        if count > 0:
            return format_html('<span style="color: green; font-weight: bold;">{}</span>', count)
        return format_html('<span style="color: gray;">0</span>')
    surveys_count.short_description = "Опросов"
    
    def created_at_short(self, obj):
        return obj.created_at.strftime('%d.%m.%Y %H:%M')
    created_at_short.short_description = "Регистрация"
    
    actions = ['activate_users', 'deactivate_users', 'make_staff']
    
    def activate_users(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f"Активировано пользователей: {count}")
    activate_users.short_description = "✓ Активировать выбранных"
    
    def deactivate_users(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f"Деактивировано пользователей: {count}")
    deactivate_users.short_description = "✗ Деактивировать выбранных"
    
    def make_staff(self, request, queryset):
        count = queryset.update(is_staff=True)
        self.message_user(request, f"Назначено персоналом: {count}")
    make_staff.short_description = "⭐ Сделать персоналом"

class RoleAdmin(admin.ModelAdmin):
    list_display = ('name', 'users_count', 'active_users_count')
    search_fields = ('name',)
    
    def users_count(self, obj):
        count = obj.user_set.count()
        return format_html('<span style="font-weight: bold;">{}</span>', count)
    users_count.short_description = "Всего пользователей"
    
    def active_users_count(self, obj):
        count = obj.user_set.filter(is_active=True).count()
        if count > 0:
            return format_html('<span style="color: green;">{}</span>', count)
        return format_html('<span style="color: gray;">0</span>')
    active_users_count.short_description = "Активных"

admin.site.register(User, CustomUserAdmin)
admin.site.register(Role, RoleAdmin)