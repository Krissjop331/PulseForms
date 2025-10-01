# PulseForms — платформа опросов на Django

> Современное веб‑приложение для создания и прохождения опросов с учетом ролей пользователей, лимитов по времени и приватности. Готово для демонстрации в портфолио и публикации на GitHub.

## ✨ Основные возможности

- 📋 **Опросы и категории**: создание опросов, группировка по категориям и цветовые метки.
- 🧩 **Типы вопросов**: текст, число, дата, email, одиночный выбор (radio), множественный выбор (checkbox), шкала/оценка.
- 🔗 **Условная логика**: вопросы можно показывать в зависимости от ответа на другой вопрос.
- 👥 **Роли и доступ**: публичные/приватные опросы, ограничение по ролям и спискам пользователей.
- 🕒 **Ограничения**: прохождение 1 раз / раз в день / раз в неделю / без ограничений; окна доступности (start/end), лимит количества ответов, таймер на опрос.
- 📝 **Черновики**: сохранение ответов как черновик и последующая отправка.
- 📈 **Статистика и экспорт**: страница результатов с агрегатами и выгрузкой CSV/JSON.
- 🔐 **Кастомная модель пользователя**: `accounts.User` с ролями (`Role`), логин по email.
- 🧭 **Админка**: удобные списки, инлайны ответов, счетчики пользователей/вопросов/ответов.
- 🎨 **UI**: Tailwind (CDN), адаптивные шаблоны, мелкие UX‑улучшения (подсветка, авто‑hide сообщений).

## 🧱 Архитектура

- **Backend**: Django 5.x, Django REST Framework (заложены сериализаторы/JWT).
- **БД**: MySQL (`mysqlclient`).
- **Приложения**:
  - `accounts` — роли, кастомный пользователь, вход/регистрация, профиль.
  - `surveys` — категории, опросы, группы вопросов, вопросы, варианты, ответы и результаты.
- **Шаблоны**: `templates` внутри приложений (`accounts/templates`, `surveys/templates`).
- **Статика**: `static/css`, `static/js`.

### Ключевые модели

- `SurveyCategory(name, color, description)`
- `Survey(title, privacy, response_type, start_date, end_date, required_role, allowed_users, max_responses, time_limit, randomize_questions, …)`
- `QuestionGroup(title, order, survey)`
- `Question(text, type, is_required, min/max, depends_on, show_when_choice, group, order, …)`
- `Choice(text, value, order, question)`
- `Response(user, survey, started_at, submitted_at, is_draft, ip_address)`
- `Answer(response, question, choice | [choices], text_answer, number_answer, date_answer, file_answer)`

## 🚀 Быстрый старт (локально)

**Требования**: Python 3.11–3.13, MySQL 8+, Node.js (опционально — если захотите собирать Tailwind локально), Git.

```bash
# 1) Клонирование
git clone https://github.com/<your-username>/pulseforms.git
cd pulseforms  # или в папку проекта

# 2) Виртуальное окружение
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 3) Зависимости
pip install -r requirements.txt
```

### Настройка MySQL

Создайте БД и пользователя (пример):

```sql
CREATE DATABASE survey_db_update2 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'survey_user'@'localhost' IDENTIFIED BY 'strong_password';
GRANT ALL PRIVILEGES ON survey_db_update2.* TO 'survey_user'@'localhost';
FLUSH PRIVILEGES;
```

Затем откройте `survey_app/settings.py` и отредактируйте блок `DATABASES`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'survey_db_update2',
        'USER': 'survey_user',
        'PASSWORD': 'strong_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### Миграции и старт

```bash
python manage.py migrate
# В проекте настроен сидер через post_migrate сигнал:
#  - создаются роли ('студенты', 'учитель', 'родители', 'администратор', 'пользователь', 'superadmin')
#  - создаются аккаунты:
#      admin@gmail.com / admin
#      user@gmail.com  / user

python manage.py runserver
```

Откройте:

- Приложение — `http://127.0.0.1:8000/`
- Админка — `http://127.0.0.1:8000/admin/` (вход `admin@gmail.com / admin`)

## 🧭 Навигация по UI

- **/ — список опросов** с поиском, фильтрацией по категориям и индикаторами доступности.
- **/\<survey_id>/ — прохождение опроса** (валидация обязательных полей, поддержка типов вопросов).
- **/\<survey_id>/results/ — результаты**: сводные данные, диаграммы (в шаблоне), экспорт CSV/JSON.
- **/accounts/login, /accounts/register, /accounts/profile** — аутентификация и профиль.

## 🧪 API (черновой задел)

В репозитории есть сериализаторы DRF и JWT (SimpleJWT), но **эндпоинты ещё не подключены**. При желании можно добавить `api/` с вьюсетами и выдачей схемы (OpenAPI/Swagger).

## 🛠️ Скрипты разработчика

- Tailwind подключён через CDN в шаблоне. В `package.json` добавлены devDeps для Tailwind v4/PostCSS на будущее.
  Для production можно собрать стили и заменить CDN на локальные ассеты.

## 📁 Структура проекта (сокращённо)

```
survey_app/
├─ accounts/
│  ├─ admin.py, models.py, forms.py, views.py, urls.py, signals.py, serializers.py
│  └─ templates/ (base.html, login.html, register.html, profile.html)
├─ surveys/
│  ├─ admin.py, models.py, forms.py, views.py, urls.py, serializers.py, templatetags/
│  └─ templates/ (survey_list.html, survey_detail.html, survey_result.html, …)
├─ static/
│  ├─ css/styles.css
│  └─ js/main.js
├─ survey_app/
│  ├─ settings.py, urls.py, wsgi.py, asgi.py
└─ manage.py
```

## ✅ Готово для портфолио

Добавьте репозиторий на GitHub и залейте код:

```bash
git init
git add .
git commit -m "feat: initial import of PulseForms (Django survey platform)"
git branch -M main
git remote add origin https://github.com/<your-username>/pulseforms.git
git push -u origin main
```

## ⚠️ Известные нюансы и TODO

- `accounts/forms.py` и `accounts/decorators.py` используют `django.contrib.auth.models.User` — нужно заменить на `get_user_model()` (иначе конфликт с кастомной моделью пользователя).
- `surveys/serializers.py` ссылается на `Poll`, которого нет — привести в соответствие актуальным моделям (`Survey`, `Response`, `Answer`) или удалить файл до внедрения API.
- В `settings.py` нет `MEDIA_URL`/`MEDIA_ROOT`, но в `urls.py` есть привязка `static(settings.MEDIA_URL, ...)`. Добавьте:
  ```python
  MEDIA_URL = "/media/"
  MEDIA_ROOT = BASE_DIR / "media"
  ```
- Хардкод БД в `settings.py`. Рекомендуется вынести в .env (например, через `python-decouple`/`django-environ`).
- Tailwind: сейчас CDN + devDeps. На проде собрать локально и подключить минифицированные стили.
- Добавить тесты (`tests.py`) и CI (GitHub Actions) при желании.

## 🏷️ Лицензия

MIT (можете заменить на свою).

---

### Краткое описание для GitHub

> **PulseForms** — платформа опросов на Django (MySQL): категории, роли/доступ, черновики, лимиты и окно доступности, результаты с экспортом CSV/JSON. Готово к запуску локально, удобно для демонстрации в портфолио.
