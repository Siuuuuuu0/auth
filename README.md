## как поднять

```bash
pip install -r requirements.txt
copy .env.example .env
```

Postgres - docker compose up -d

```bash
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

## тестовые юзеры

- admin@example.com / Admin123! - админ
- manager@example.com / Manager123! - documents + orders
- viewer@example.com / Viewer123! - только reports read

## авторизация

После логина получаем access_token и refresh_token  
Далее заголовок

Authorization: Bearer <access_token>

Access по умолчанию час. Refresh дольше и лежит ещё и в БД для logout.

- 401 - токена нет, токен плохой или истек
- 403 - пользователь есть, но не доступа

Права вида documents:read, orders:read наазначаются через роли

## endpoints

### auth / профиль

- `POST /api/auth/register/` - email, password, password_confirm, фио
- `POST /api/auth/login/`
- `POST /api/auth/logout/` - в теле `refresh_token`, нужен access в заголовке
- `POST /api/auth/refresh/` - в теле `refresh_token`, отдаёт новую пару
- `POST /api/users/me/password/` - current_password, new_password, new_password_confirm
- `DELETE /api/users/me/` - мягкое удаление, `is_active=false`; refresh в теле по желанию

### admin (только роль admin)

`/api/admin/resources/`, `actions/`, `permissions/`, `roles/`, `role-permissions/`, `user-roles/`, `users/<id>/roles/` - GET/POST/PATCH/DELETE

### проверка прав

- `GET /api/documents/` - нужен `documents:read`
- `POST /api/documents/create/` - `documents:create`
- `GET /api/orders/` - `orders:read`
- `GET /api/reports/` - `reports:read`

## refresh

Когда access истек:

```json
POST /api/auth/refresh/
{"refresh_token": "..."}
```

В ответе новые `access_token` и `refresh_token`. Старый refresh больше не принимается.

## пример login (curl, windows)

```bash
curl -X POST http://127.0.0.1:8000/api/auth/login/ ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"manager@example.com\",\"password\":\"Manager123!\"}"
```

Потом подставляем access в `-H "Authorization: Bearer ..."` на остальные запросы.

## тесты

```bash
python -m pytest
```
 
`tests/test_auth.py` - регистрация, login/logout, refresh, пароль, удаление аккаунта  
`tests/test_authorization.py` - 401/403 и admin api

Добавлено: модель User, bcrypt, JWT через PyJWT, refresh в таблице, RBAC в своих таблицах, проверка прав в `AuthorizationService`.
