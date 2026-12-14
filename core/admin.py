from django.contrib import admin

from .models import Enquiry, MediaUpload


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "topic", "created", "is_read")
    list_filter = ("topic", "is_read")


admin.site.register(MediaUpload)
