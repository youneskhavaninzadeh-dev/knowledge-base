"""Three end-to-end scenarios in a real browser (the installed Edge, or E2E_BROWSER=chrome).

Run:  python manage.py test e2e          (E2E_HEADED=1 to watch the browser)
"""
import os
from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from playwright.sync_api import expect, sync_playwright

from accounts.models import User

# Playwright's sync API runs an event loop, which Django would otherwise reject.
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")

PASSWORD = "E2e-Test-Pass-99"
SHOTS = Path(settings.BASE_DIR) / "test-artifacts"


class ScenarioTests(StaticLiveServerTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        headed = os.environ.get("E2E_HEADED") == "1"
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(
            channel=os.environ.get("E2E_BROWSER", "msedge"), headless=not headed, slow_mo=600 if headed else 0
        )

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        super().tearDownClass()

    def setUp(self):
        for name, role in [("author", User.Role.AUTHOR), ("reader", User.Role.READER)]:
            User.objects.create_user(name, password=PASSWORD, role=role)

    def login(self, username):
        context = self.browser.new_context()
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(10_000)
        page.goto(f"{self.live_server_url}/login/")
        page.locator("#id_username").fill(username)
        page.locator("#id_password").fill(PASSWORD)
        page.get_by_role("button", name="ورود").click()
        expect(page.get_by_role("button", name="خروج")).to_be_visible()
        return page

    def publish(self, page, title, body, tags=""):
        page.get_by_role("link", name="مقاله جدید").click()
        page.locator("#id_title").fill(title)
        page.locator("#id_status").select_option("published")
        page.locator("#id_body").fill(body)
        page.locator("#id_tag_names").fill(tags)
        page.get_by_role("button", name="ذخیره").click()
        expect(page.get_by_role("heading", name=title)).to_be_visible()
        return page.url

    def shot(self, page, name):
        SHOTS.mkdir(exist_ok=True)
        page.screenshot(path=SHOTS / f"{name}.png", full_page=True)

    def test_1_publish_then_find_with_search(self):
        author = self.login("author")
        self.publish(author, "راهنمای کتابخانه", "## امانت\nامانت کتاب دو هفته است.", "آموزش، کتاب")

        reader = self.login("reader")
        expect(reader.get_by_role("link", name="مقاله جدید")).to_have_count(0)
        reader.get_by_role("link", name="جستجو", exact=True).click()
        reader.locator("#id_q").fill("امانت كتاب")  # Arabic kaf on purpose
        reader.get_by_role("button", name="جستجو").click()
        expect(reader.locator("#result-count")).to_have_text("1 نتیجه")
        expect(reader.locator("mark").first).to_be_visible()
        self.shot(reader, "scenario1-search")

    def test_2_rating_and_feedback_cycle(self):
        author = self.login("author")
        url = self.publish(author, "تنظیم چاپگر", "چاپگر را به شبکه وصل کنید.")
        before = int(author.locator("#quality-score").inner_text())

        reader = self.login("reader")
        reader.goto(url)
        reader.locator("#id_score").select_option("5")
        reader.get_by_role("button", name="ثبت امتیاز").click()
        expect(reader.locator("#rating-average")).to_have_text("5.0")
        self.assertGreater(int(reader.locator("#quality-score").inner_text()), before)
        reader.locator("#id_kind").select_option("error")
        reader.locator("#id_message").fill("نام چاپگر نوشته نشده است.")
        reader.get_by_role("button", name="ارسال بازخورد").click()
        expect(reader.locator("#feedback")).to_contain_text("نام چاپگر نوشته نشده است.")

        author.reload()
        author.get_by_role("button", name="رسیدگی شد").click()
        expect(author.locator("#feedback .badge", has_text="رسیدگی شد")).to_be_visible()
        self.shot(author, "scenario2-feedback")

    def test_3_edit_history_and_restore(self):
        author = self.login("author")
        url = self.publish(author, "آیین‌نامه دورکاری", "دورکاری دو روز در هفته مجاز است.")
        author.get_by_role("link", name="ویرایش").click()
        author.locator("#id_body").fill("دورکاری سه روز در هفته مجاز است.")
        author.locator("#id_change_note").fill("افزایش روزها")
        author.get_by_role("button", name="ذخیره").click()
        expect(author.locator(".body")).to_contain_text("سه روز")

        author.get_by_role("link", name="تاریخچه").click()
        expect(author.get_by_role("cell", name="افزایش روزها")).to_be_visible()
        author.get_by_role("link", name="نسخه 2").click()
        expect(author.locator(".diff .add")).to_contain_text("سه روز")
        expect(author.locator(".diff .del")).to_contain_text("دو روز")
        self.shot(author, "scenario3-diff")

        author.goto(f"{url}history/")
        author.get_by_role("button", name="بازگردانی").click()
        expect(author.locator(".body")).to_contain_text("دو روز")
