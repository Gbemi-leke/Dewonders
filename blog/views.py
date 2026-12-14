from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .models import Category, Post

PER_PAGE = 6


def post_list(request):
    qs = Post.objects.filter(status=Post.PUBLISHED).select_related("category")
    category = None
    slug = request.GET.get("category")
    if slug:
        category = Category.objects.filter(slug=slug).first()
        if category:
            qs = qs.filter(category=category)

    featured = None
    if not category and request.GET.get("page") in (None, "", "1"):
        featured = qs.filter(featured=True).first()
        if featured:
            qs = qs.exclude(pk=featured.pk)

    page = Paginator(qs, PER_PAGE).get_page(request.GET.get("page"))
    return render(request, "blog/list.html", {
        "featured": featured,
        "page": page,
        "categories": Category.objects.all(),
        "active_category": category,
    })


def post_detail(request, slug):
    post = get_object_or_404(Post.objects.select_related("category", "author"), slug=slug)
    # drafts are only visible to signed-in staff (preview)
    if post.status != Post.PUBLISHED and not request.user.is_staff:
        from django.http import Http404
        raise Http404
    related = Post.objects.filter(status=Post.PUBLISHED).exclude(pk=post.pk)[:3]
    return render(request, "blog/detail.html", {"post": post, "related": related})
