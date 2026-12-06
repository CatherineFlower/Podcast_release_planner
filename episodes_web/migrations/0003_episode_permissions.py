from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("episodes_web", "0002_alter_episode_status")]
    operations = [
        migrations.AlterModelOptions(
            name="episode",
            options={
                "ordering": ["release_date", "pk"],
                "verbose_name": "Выпуск",
                "verbose_name_plural": "Выпуски",
                "permissions": [
                    ("cancel_episode", "Может отменять любые выпуски"),
                ],
            },
        ),
    ]
