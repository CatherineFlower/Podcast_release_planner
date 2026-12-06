from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("episodes_web", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="episode",
            name="status",
            field=models.CharField(
                choices=[
                    ("idea", "Идея"),
                    ("planned", "Запланирован"),
                    ("recording", "Идет запись"),
                    ("ready", "Готов к публикации"),
                    ("published", "Опубликован"),
                    ("cancelled", "Отменён"),
                ],
                default="idea",
                max_length=20,
                verbose_name="Статус",
            ),
        ),
    ]
