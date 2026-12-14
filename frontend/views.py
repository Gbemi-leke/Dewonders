from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404

# Create your views here.


# ── INDEX ─────────────────────────────────────────────────────
def index(request):
    return render(request, 'frontend/index.html')


# ── ABOUT ───────────────────────────────────────────
def about(request):
    return render(request, 'frontend/about.html')

# ── BLOG ───────────────────────────────────────────
def blog(request):
    return render(request, 'frontend/blog.html')

# ── CONTACT ───────────────────────────────────────────
def contact(request):
    return render(request, 'frontend/contact.html')
