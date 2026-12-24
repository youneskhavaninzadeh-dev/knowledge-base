from django.contrib import admin

from .models import Article, Category

admin.site.register(Category)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    # Content is edited in the site itself so that history and the search index stay correct.
    list_display = ("title", "author", "status", "updated_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
