from django.db.models.signals import post_migrate
from django.dispatch import receiver
from django.utils import timezone
from .models import User, Role

@receiver(post_migrate)
def create_initial_data(sender, **kwargs):
    if sender.name == 'accounts':
        default_roles = ['студенты', 'учитель', 'родители', 'администратор', 'пользователь', 'superadmin']
        for role_name in default_roles:
            Role.objects.get_or_create(name=role_name)

        # Создание суперпользователя
        if not User.objects.filter(email='admin@gmail.com').exists():
            admin_user = User.objects.create_superuser(
                email='admin@gmail.com',
                username='admin',
                password='admin'
            )
            admin_user.role = Role.objects.get(name='superadmin')
            admin_user.save()
            print("✅ Создан суперпользователь: admin@gmail.com")

        # Создание обычного пользователя
        if not User.objects.filter(email='user@gmail.com').exists():
            user_role = Role.objects.get(name='пользователь')
            user = User.objects.create_user(
                email='user@gmail.com',
                username='user',
                password='user',
                role=user_role
            )
            print("✅ Создан обычный пользователь: user@gmail.com")