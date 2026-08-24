from django.db import migrations


def seed_default_voice(apps, schema_editor):
    Voice = apps.get_model('web', 'Voice')
    Voice.objects.get_or_create(
        voice_id='longanyang',
        defaults={'name': '龙安阳'},
    )


class Migration(migrations.Migration):
    dependencies = [
        ('web', '0009_voice_character_voice'),
    ]

    operations = [
        migrations.RunPython(seed_default_voice, migrations.RunPython.noop),
    ]
