from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm

from blog.models import Category, Post
from core.models import MediaUpload

MAX_IMAGE_MB = 5


class StaffAuthForm(AuthenticationForm):
    username = forms.CharField(label="Email or username", widget=forms.TextInput(attrs={
        "placeholder": "wonderstechofficial@gmail.com", "autofocus": True, "autocomplete": "username"}))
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


class ProfileForm(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ["first_name", "last_name", "username", "email"]
        widgets = {
            "first_name": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "last_name": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "username": forms.TextInput(attrs={"autocomplete": "username"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
        }

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip()
        if not email:
            raise forms.ValidationError("Email is required so you can sign in with it.")
        User = get_user_model()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Another account already uses this email.")
        return email


class StaffPasswordForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.widget.attrs.setdefault("class", "")
