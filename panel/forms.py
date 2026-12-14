from django import forms
from django.contrib.auth.forms import AuthenticationForm

from blog.models import Category, Post
from core.models import MediaUpload

MAX_IMAGE_MB = 5


class StaffAuthForm(AuthenticationForm):
    username = forms.CharField(label="Email or username", widget=forms.TextInput(attrs={
        "placeholder": "admin@dewonderstech.com", "autofocus": True, "autocomplete": "username"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        "placeholder": "••••••••", "autocomplete": "current-password"}))

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise forms.ValidationError("This account does not have dashboard access.", code="no_access")


def _check_image(f):
    if f and hasattr(f, "size") and f.size > MAX_IMAGE_MB * 1024 * 1024:
        raise forms.ValidationError(f"Image is too large (max {MAX_IMAGE_MB} MB).")
    return f


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "excerpt", "body", "cover", "category", "status", "featured"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Post title"}),
            "excerpt": forms.TextInput(attrs={"placeholder": "One or two sentences shown on the blog card"}),
            "body": forms.Textarea(attrs={"rows": 16, "placeholder": "Write the article. Leave a blank line between paragraphs."}),
        }

    def clean_cover(self):
        return _check_image(self.cleaned_data.get("cover"))


class MediaForm(forms.ModelForm):
    class Meta:
        model = MediaUpload
        fields = ["title", "file"]
        widgets = {"title": forms.TextInput(attrs={"placeholder": "e.g. Hero background"})}

    def clean_file(self):
        return _check_image(self.cleaned_data.get("file"))


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name"]
        widgets = {"name": forms.TextInput(attrs={"placeholder": "New category name"})}
