from django.contrib import messages
from django.shortcuts import redirect, render

from blog.models import Post

from .forms import EnquiryForm


def home(request):
    return render(request, "core/index.html")


def about(request):
    return render(request, "core/about.html")


def contact(request):
    if request.method == "POST":
        form = EnquiryForm(request.POST)
        if form.is_valid():
            if not form.is_spam():   # bots get the same thank-you but nothing is saved
                form.save()
            messages.success(request, "Thanks — your message has been sent. We'll get back to you soon.")
            return redirect("core:contact")
    else:
        # allows links like /contact/?topic=training
        form = EnquiryForm(initial={"topic": request.GET.get("topic", "general")})
    return render(request, "core/contact.html", {"form": form})
