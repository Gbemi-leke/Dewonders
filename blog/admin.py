from django.contrib import admin

from .models import Category, Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "featured", "category", "published_at")
    list_filter = ("status", "category")
    prepopulated_fields = {"slug": ("title",)}


admin.site.register(Category)
