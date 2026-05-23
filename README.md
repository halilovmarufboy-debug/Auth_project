# Auth Service

Backend-приложение с собственной системой аутентификации и авторизации. Реализовано на Django + DRF без использования стандартного `django.contrib.auth`.

## Технологии

- Python 3.11
- Django 4.2 + Django REST Framework
- PostgreSQL 15
- PyJWT — генерация и верификация токенов
- bcrypt — хэширование паролей
- Docker / docker-compose

---

## Схема базы данных

### `users`
| Поле           | Тип          | Описание                                      |
|----------------|--------------|-----------------------------------------------|
| id             | bigint PK    |                                               |
| first_name     | varchar      |                                               |
| last_name      | varchar      |                                               |
| patronymic     | varchar      | Отчество, необязательное                      |
| email          | varchar UQ   | Логин пользователя                            |
| password_hash  | varchar      | bcrypt-хэш пароля                             |
| is_active      | bool         | False = мягко удалённый аккаунт               |
| role_id        | FK → roles   |                                               |
| created_at     | timestamptz  |                                               |
| updated_at     | timestamptz  |                                               |

### `sessions`
| Поле       | Тип         | Описание                                           |
|------------|-------------|----------------------------------------------------|
| id         | bigint PK   |                                                    |
| user_id    | FK → users  |                                                    |
| token      | varchar UQ  | JWT-токен доступа                                  |
| created_at | timestamptz |                                                    |
| expires_at | timestamptz | Время истечения токена                             |
| is_revoked | bool        | True после logout или удаления аккаунта            |

### `roles`
| Поле        | Тип       | Описание              |
|-------------|-----------|-----------------------|
| id          | bigint PK |                       |
| name        | varchar   | admin, manager и т.д. |
| description | text      |                       |

### `business_elements`
| Поле        | Тип       | Описание                                     |
|-------------|-----------|----------------------------------------------|
| id          | bigint PK |                                              |
| name        | varchar   | products, stores, orders, users, access_rules|
| description | text      |                                              |

### `access_roles_rules`
| Поле               | Тип           | Описание                                                  |
|--------------------|---------------|-----------------------------------------------------------|
| id                 | bigint PK     |                                                           |
| role_id            | FK → roles    |                                                           |
| element_id         | FK → business_elements |                                                  |
| read_permission    | bool          | Чтение собственных объектов                               |
| read_all_permission| bool          | Чтение всех объектов                                      |
| create_permission  | bool          |                                                           |
| update_permission  | bool          | Редактирование собственных объектов                       |
| update_all_permission | bool       | Редактирование всех объектов                              |
| delete_permission  | bool          | Удаление собственных объектов                             |
| delete_all_permission | bool       | Удаление всех объектов                                    |

---

## Система разграничения прав

Каждый пользователь имеет одну роль. Доступ к ресурсу определяется по правилу в `access_roles_rules`:

- Права `*_all` означают действие над любым объектом системы.
- Права без `_all` означают действие только над объектами, у которых `owner_id` совпадает с id текущего пользователя.
- Роль `admin` имеет полный доступ ко всему без проверки таблицы правил.

При каждом запросе кастомный middleware (`AuthMiddleware`) извлекает JWT из заголовка `Authorization: Bearer <token>`, верифицирует его, проверяет сессию в БД и устанавливает `request.user`. Если токен отсутствует или невалиден — `request.user = None`, и защищённые эндпоинты возвращают 401.

### Стартовые роли и права

| Роль    | products | stores | orders | users   |
|---------|----------|--------|--------|---------|
| admin   | полный   | полный | полный | полный  |
| manager | read_all, create, update_all | read_all, create, update_all | read_all, update_all | read_all |
| user    | read     | read   | read + create + update + delete (own) | — |
| guest   | read     | read   | —      | —       |

---

## Запуск

```bash
docker-compose up --build
```

После запуска автоматически выполняются миграции и наполнение тестовыми данными.

---

## Тестовые пользователи

| Email                  | Пароль        | Роль    |
|------------------------|---------------|---------|
| admin@example.com      | Admin1234!    | admin   |
| manager@example.com    | Manager1234!  | manager |
| user@example.com       | User1234!     | user    |
| guest@example.com      | Guest1234!    | guest   |

---

## API

### Аутентификация

```
POST /api/auth/register/
POST /api/auth/login/
POST /api/auth/logout/          # Bearer token required
GET  /api/auth/me/              # Bearer token required
PATCH /api/auth/me/             # Bearer token required
DELETE /api/auth/me/            # Bearer token required — мягкое удаление
```

### Управление доступом (только admin)

```
GET/POST   /api/access/roles/
GET/PATCH/DELETE /api/access/roles/<id>/

GET/POST   /api/access/elements/

GET/POST   /api/access/rules/
GET/PATCH/DELETE /api/access/rules/<id>/

POST /api/access/assign-role/   body: { "user_id": 5, "role_id": 2 }
```

### Бизнес-объекты (mock)

```
GET/POST   /api/products/
GET/PATCH/DELETE /api/products/<id>/

GET        /api/stores/

GET/POST   /api/orders/
```

---

## Аутентификация: принцип работы

1. При логине создаётся JWT (`HS256`, TTL 1 час) и сохраняется запись в таблице `sessions`.
2. При каждом запросе middleware читает токен из заголовка, декодирует его, находит активную сессию в БД и кладёт пользователя в `request.user`.
3. Logout отзывает сессию (`is_revoked=True`) — повторное использование токена невозможно даже до истечения TTL.
4. Мягкое удаление аккаунта устанавливает `is_active=False` и одновременно отзывает текущую сессию.
