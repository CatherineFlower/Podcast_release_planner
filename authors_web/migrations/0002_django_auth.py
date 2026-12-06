import django.contrib.auth.models
import django.contrib.auth.validators
import django.utils.timezone
from django.db import migrations, models


def convert_users(apps, schema_editor):
    from authors_web.hashers import wrap_legacy_hash
    User = apps.get_model("authors_web", "User")
    for user in User.objects.all():
        user.password = wrap_legacy_hash(user.password_hash)
        user.is_staff = user.role == "admin"
        user.is_superuser = user.role == "admin"
        user.save(update_fields=["password", "is_staff", "is_superuser"])


class Migration(migrations.Migration):
    dependencies = [
        ("authors_web", "0001_initial"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]
    operations = [
        migrations.RenameField("user", "login", "username"),
        migrations.AlterField("user", "username", models.CharField(
            error_messages={"unique": "A user with that username already exists."},
            help_text="Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.",
            max_length=150, unique=True,
            validators=[django.contrib.auth.validators.UnicodeUsernameValidator()],
            verbose_name="username",
        )),
        migrations.AddField("user", "password", models.CharField(default="!", max_length=128, verbose_name="password"), preserve_default=False),
        migrations.AddField("user", "last_login", models.DateTimeField(blank=True, null=True, verbose_name="last login")),
        migrations.AddField("user", "is_superuser", models.BooleanField(default=False, help_text="Designates that this user has all permissions without explicitly assigning them.", verbose_name="superuser status")),
        migrations.AddField("user", "first_name", models.CharField(blank=True, max_length=150, verbose_name="first name")),
        migrations.AddField("user", "last_name", models.CharField(blank=True, max_length=150, verbose_name="last name")),
        migrations.AddField("user", "email", models.EmailField(blank=True, max_length=254, verbose_name="email address")),
        migrations.AddField("user", "is_staff", models.BooleanField(default=False, help_text="Designates whether the user can log into this admin site.", verbose_name="staff status")),
        migrations.AddField("user", "is_active", models.BooleanField(default=True, help_text="Designates whether this user should be treated as active. Unselect this instead of deleting accounts.", verbose_name="active")),
        migrations.AddField("user", "date_joined", models.DateTimeField(default=django.utils.timezone.now, verbose_name="date joined")),
        migrations.AddField("user", "groups", models.ManyToManyField(blank=True, help_text="The groups this user belongs to. A user will get all permissions granted to each of their groups.", related_name="user_set", related_query_name="user", to="auth.group", verbose_name="groups")),
        migrations.AddField("user", "user_permissions", models.ManyToManyField(blank=True, help_text="Specific permissions for this user.", related_name="user_set", related_query_name="user", to="auth.permission", verbose_name="user permissions")),
        migrations.RunPython(convert_users),
        migrations.RemoveField("user", "password_hash"),
        migrations.AlterModelManagers("user", [("objects", django.contrib.auth.models.UserManager())]),
    ]
