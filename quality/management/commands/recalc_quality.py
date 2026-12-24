from django.core.management.base import BaseCommand

from articles.models import Article
from quality.scoring import recalculate


class Command(BaseCommand):
    help = "Recalculate every quality score (freshness decays with time, so run this daily)."

    def handle(self, *args, **options):
        for article in Article.objects.all():
            recalculate(article)
        self.stdout.write("done")
