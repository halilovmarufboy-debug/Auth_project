from django.core.management.base import BaseCommand
from apps.access.models import Role, BusinessElement, AccessRule
from apps.users.models import User
from apps.users.tokens import hash_password


ROLES = [
    ('admin', 'Full system access'),
    ('manager', 'Can manage products, stores and view all orders'),
    ('user', 'Regular customer — can place orders, view own data'),
    ('guest', 'Read-only access to public product listings'),
]

ELEMENTS = [
    ('products', 'Product catalog'),
    ('stores', 'Store locations'),
    ('orders', 'Customer orders'),
    ('users', 'User accounts'),
    ('access_rules', 'RBAC rules'),
]

RULES = [
    # (role, element, read, read_all, create, update, update_all, delete, delete_all)
    ('manager', 'products', True, True, True, True, True, False, False),
    ('manager', 'stores',   True, True, True, True, True, False, False),
    ('manager', 'orders',   True, True, False, True, True, False, False),
    ('manager', 'users',    True, True, False, False, False, False, False),

    ('user', 'products', True, False, False, False, False, False, False),
    ('user', 'stores',   True, False, False, False, False, False, False),
    ('user', 'orders',   True, False, True,  True,  False, True,  False),

    ('guest', 'products', True, False, False, False, False, False, False),
    ('guest', 'stores',   True, False, False, False, False, False, False),
]

TEST_USERS = [
    ('Admin', 'System', '', 'admin@example.com', 'Admin1234!', 'admin'),
    ('Anna', 'Ivanova', 'Petrovna', 'manager@example.com', 'Manager1234!', 'manager'),
    ('Ivan', 'Petrov', 'Ivanovich', 'user@example.com', 'User1234!', 'user'),
    ('Guest', 'User', '', 'guest@example.com', 'Guest1234!', 'guest'),
]


class Command(BaseCommand):
    help = 'Seed database with initial roles, rules and test users'

    def handle(self, *args, **options):
        role_map = {}
        for name, desc in ROLES:
            role, _ = Role.objects.get_or_create(name=name, defaults={'description': desc})
            role_map[name] = role
            self.stdout.write(f'Role: {name}')

        element_map = {}
        for name, desc in ELEMENTS:
            el, _ = BusinessElement.objects.get_or_create(name=name, defaults={'description': desc})
            element_map[name] = el
            self.stdout.write(f'Element: {name}')

        for role_name, elem_name, read, read_all, create, update, update_all, delete, delete_all in RULES:
            AccessRule.objects.update_or_create(
                role=role_map[role_name],
                element=element_map[elem_name],
                defaults=dict(
                    read_permission=read,
                    read_all_permission=read_all,
                    create_permission=create,
                    update_permission=update,
                    update_all_permission=update_all,
                    delete_permission=delete,
                    delete_all_permission=delete_all,
                ),
            )
            self.stdout.write(f'Rule: {role_name} -> {elem_name}')

        for first, last, patronymic, email, password, role_name in TEST_USERS:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'first_name': first,
                    'last_name': last,
                    'patronymic': patronymic,
                    'password_hash': hash_password(password),
                    'role': role_map[role_name],
                },
            )
            if not created:
                user.role = role_map[role_name]
                user.save(update_fields=['role'])
            self.stdout.write(f'User: {email} / {password} [{role_name}]')

        self.stdout.write(self.style.SUCCESS('Seed complete.'))
