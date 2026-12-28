from django.db import migrations


def seed_currencies(apps, schema_editor):
    Currency = apps.get_model("exchange", "Currency")

    currencies = [
        ("XAF", "Franc CFA", 0),
        ("USD", "Dollar américain", 2),
        ("EUR", "Euro", 2),
    ]

    for code, name, decimal_places in currencies:
        Currency.objects.get_or_create(
            code=code,
            defaults={
                "name": name,
                "decimal_places": decimal_places,
                "is_active": True,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ("exchange", "0003_alter_exchangerate_options_and_more"),
    ]

    operations = [
        migrations.RunPython(
            seed_currencies,
            reverse_code=migrations.RunPython.noop,
        ),
    ]
