from django.db import migrations


class Migration(migrations.Migration):
    initial = True
    dependencies = [("articles", "0001_initial")]
    operations = [
        migrations.RunSQL(
            "CREATE VIRTUAL TABLE search_index USING fts5(title, summary, tags, body, tokenize='unicode61')",
            "DROP TABLE search_index",
        )
    ]
