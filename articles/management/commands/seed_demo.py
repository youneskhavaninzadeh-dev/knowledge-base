"""Demo users and articles for local testing only."""
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from accounts.models import User
from articles.forms import ArticleForm
from articles.models import Article, Category
from versioning.services import save_form

DEMO_PASSWORD = "Demo-Pass-1234"
USERS = [
    ("admin", User.Role.ADMIN, "مدیر", "سامانه"),
    ("author", User.Role.AUTHOR, "نویسنده", "نمونه"),
    ("reader", User.Role.READER, "خواننده", "نمونه"),
]
ARTICLES = [
    (
        "راهنمای مرخصی کارکنان",
        "روش ثبت و تأیید مرخصی",
        "منابع انسانی",
        "منابع انسانی، مرخصی",
        "## ثبت درخواست\nدرخواست مرخصی باید حداقل سه روز قبل ثبت شود.\n\n## تأیید\nمدیر واحد درخواست را بررسی می‌کند.",
    ),
    (
        "اتصال به شبکه خصوصی (VPN)",
        "تنظیم VPN برای دورکاری",
        "فناوری اطلاعات",
        "شبکه، دورکاری",
        "## نصب\nابتدا نرم‌افزار را از واحد فناوری اطلاعات دریافت کنید.\n\n## اتصال\nنام کاربری سازمانی خود را وارد کنید.",
    ),
]


class Command(BaseCommand):
    help = "Create demo users and articles (DEBUG mode only)."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Demo accounts have a public password; refusing to run with DEBUG off.")
        users = {}
        for username, role, first, last in USERS:
            user, created = User.objects.get_or_create(
                username=username, defaults={"role": role, "first_name": first, "last_name": last}
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.is_staff = user.is_superuser = role == User.Role.ADMIN
                user.save()
            users[username] = user
        for title, summary, category, tag_names, body in ARTICLES:
            if Article.objects.filter(title=title).exists():
                continue
            form = ArticleForm(
                {
                    "title": title,
                    "summary": summary,
                    "category": Category.objects.get_or_create(name=category)[0].pk,
                    "status": Article.Status.PUBLISHED,
                    "body": body,
                    "tag_names": tag_names,
                }
            )
            form.instance.author = users["author"]
            if not form.is_valid():
                raise CommandError(form.errors.as_text())
            save_form(form, users["author"], "ایجاد مقاله")
        self.stdout.write(self.style.SUCCESS("Demo data is ready (users: admin, author, reader)."))
