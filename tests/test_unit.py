from django.test import TestCase

from accounts.models import User
from articles.forms import ArticleForm
from articles.models import Article
from quality.scoring import completeness_points, freshness_points, rating_points
from search.services import search_articles
from versioning.services import EditConflict, restore, save_form


def make_form(instance=None, **overrides):
    data = {"title": "عنوان", "summary": "", "status": "published", "body": "متن", "tag_names": ""}
    data.update(overrides)
    form = ArticleForm(data, instance=instance)
    assert form.is_valid(), form.errors
    return form


class UnitTests(TestCase):
    def setUp(self):
        self.author = User.objects.create(username="a", role=User.Role.AUTHOR)
        self.reader = User.objects.create(username="r", role=User.Role.READER)

    def create(self, **fields):
        form = make_form(**fields)
        form.instance.author = self.author
        return save_form(form, self.author)

    def test_search_handles_persian_spelling_and_hides_drafts(self):
        published = self.create(title="کتابخانه می‌شود", tag_names="آموزش")
        self.create(title="کتابخانه محرمانه", status="draft")

        # Arabic kaf, no half-space, and a tag without the madda all match.
        for query in ["كتابخانه", "میشود", "می شود", "اموزش"]:
            with self.subTest(query=query):
                self.assertEqual(search_articles(self.reader, {"q": query}), [published])
        self.assertEqual(len(search_articles(self.author, {"q": "کتابخانه"})), 2)
        self.assertEqual(search_articles(self.reader, {"q": '" OR * NEAR('}), [])

    def test_quality_score_parts(self):
        self.assertEqual(rating_points([]), 30)
        # Many good votes outrank a single perfect one.
        self.assertGreater(rating_points([5, 5, 5, 4, 5, 5]), rating_points([5]))
        self.assertEqual(completeness_points("", "کوتاه", 0), 0)
        self.assertEqual(completeness_points("خلاصه", "## تیتر\n" + "متن " * 100, 2), 25)
        self.assertEqual((freshness_points(0), freshness_points(1000)), (15, 0))

    def test_versioning_restore_and_edit_conflict(self):
        article = self.create(body="نسخه اول", tag_names="الف")
        second = make_form(instance=article, body="نسخه دوم", tag_names="ب")
        save_form(second, self.author, base_number=1)

        stale = make_form(instance=Article.objects.get(pk=article.pk), body="ویرایش قدیمی")
        with self.assertRaises(EditConflict):
            save_form(stale, self.author, base_number=1)

        restore(article.versions.get(number=1), self.author)
        article = Article.objects.get(pk=article.pk)
        self.assertEqual(article.body, "نسخه اول")
        self.assertEqual([tag.name for tag in article.tags.all()], ["الف"])
        self.assertEqual(article.versions.count(), 3)
