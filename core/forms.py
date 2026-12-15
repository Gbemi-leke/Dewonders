from django import forms

from .models import Enquiry


class EnquiryForm(forms.ModelForm):
    # Honeypot: real visitors never see or fill this; bots usually do.
    # Named so browsers' autofill never recognises it as a normal field.
    hp_note = forms.CharField(required=False, label="", widget=forms.TextInput(attrs={
        "tabindex": "-1", "autocomplete": "off", "data-lpignore": "true", "data-form-type": "other"}))

    class Meta:
        model = Enquiry
        fields = ["name", "email", "phone", "topic", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@email.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "+234…"}),
            "message": forms.Textarea(
                attrs={"placeholder": "A short description of what you need, or the program you're interested in learning…"}
            ),
        }

    def is_spam(self):
        return bool(self.cleaned_data.get("hp_note"))
