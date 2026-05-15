from django.core.management.base import BaseCommand

from accounts.models import User
from accounts.passwords import hash_password
from authorization.models import Action, Permission, Resource, Role, RolePermission, UserRole


class Command(BaseCommand):
    help = "Заполняет БД тестовыми ролями, правами и пользователями."

    def handle(self, *args, **options):
        resources = [
            ("documents", "Документы", "Договоры и акты"),
            ("orders", "Заказы", "Заказы клиентов"),
            ("reports", "Отчёты", "Аналитические отчёты"),
        ]
        for code, name, desc in resources:
            Resource.objects.get_or_create(code=code, defaults={"name": name, "description": desc})

        actions = [
            ("read", "Просмотр"),
            ("create", "Создание"),
            ("update", "Изменение"),
            ("delete", "Удаление"),
        ]
        for code, name in actions:
            Action.objects.get_or_create(code=code, defaults={"name": name})

        permission_matrix = [
            ("documents", "read"),
            ("documents", "create"),
            ("orders", "read"),
            ("reports", "read"),
            ("reports", "create"),
        ]
        for res_code, act_code in permission_matrix:
            resource = Resource.objects.get(code=res_code)
            action = Action.objects.get(code=act_code)
            code = f"{res_code}:{act_code}"
            Permission.objects.get_or_create(
                resource=resource,
                action=action,
                defaults={"code": code},
            )

        admin_role, _ = Role.objects.get_or_create(
            code="admin",
            defaults={"name": "Администратор", "description": "Полный доступ к управлению правами"},
        )
        manager_role, _ = Role.objects.get_or_create(
            code="manager",
            defaults={"name": "Менеджер", "description": "Работа с документами и заказами"},
        )
        viewer_role, _ = Role.objects.get_or_create(
            code="viewer",
            defaults={"name": "Наблюдатель", "description": "Только чтение отчётов"},
        )

        all_permissions = Permission.objects.all()
        for perm in all_permissions:
            RolePermission.objects.get_or_create(role=admin_role, permission=perm)

        for code in ("documents:read", "documents:create", "orders:read"):
            perm = Permission.objects.get(code=code)
            RolePermission.objects.get_or_create(role=manager_role, permission=perm)

        reports_read = Permission.objects.get(code="reports:read")
        RolePermission.objects.get_or_create(role=viewer_role, permission=reports_read)

        users_spec = [
            ("admin@example.com", "Admin123!", "Иванов", "Иван", "Иванович", ["admin"]),
            ("manager@example.com", "Manager123!", "Петров", "Пётр", "", ["manager"]),
            ("viewer@example.com", "Viewer123!", "Сидоров", "Сидор", "", ["viewer"]),
        ]
        for email, password, last_name, first_name, patronymic, role_codes in users_spec:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "password_hash": hash_password(password),
                    "last_name": last_name,
                    "first_name": first_name,
                    "patronymic": patronymic,
                },
            )
            if created:
                self.stdout.write(f"Created user: {email}")
            for role_code in role_codes:
                role = Role.objects.get(code=role_code)
                UserRole.objects.get_or_create(user=user, role=role)

        self.stdout.write(self.style.SUCCESS("Seed data loaded."))
        self.stdout.write("admin@example.com / Admin123!")
        self.stdout.write("manager@example.com / Manager123!")
        self.stdout.write("viewer@example.com / Viewer123!")
