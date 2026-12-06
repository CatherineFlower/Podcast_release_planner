from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("podcasts_web", "0003_podcast_title_length"),
    ]

    operations = [
        migrations.AddField(
            model_name="podcast",
            name="cover",
            field=models.ImageField(
                blank=True,
                null=True,
                upload_to="podcasts/",
                verbose_name="Обложка",
            ),
        ),
    ]
