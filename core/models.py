from django.conf import settings
from django.db import models


class Enquiry(models.Model):
    TOPICS = [
        ("general", "General enquiry"),
        ("graphics", "Graphics Design"),
        ("uiux", "UI / UX Design"),
        ("web", "Web Development"),
        ("marketing", "Digital Marketing"),
        ("product", "Product Management"),
        ("ai", "AI Automation"),
        ("it", "Tech & IT Support"),
        ("training", "I'd like to learn / train in one of these"),
    ]

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField("Phone / WhatsApp", max_length=30, blank=True)
    topic = models.CharField(max_length=20, choices=TOPICS, default="general")
    message = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created"]
        verbose_name_plural = "enquiries"

    def __str__(self):
        return f"{self.name} — {self.get_topic_display()}"


class MediaUpload(models.Model):
    title = models.CharField(max_length=120)
    file = models.ImageField(upload_to="uploads/%Y/%m/")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    uploaded = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded"]

    def __str__(self):
        return self.title
