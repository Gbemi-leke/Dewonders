from django.core.management.base import BaseCommand
from django.utils import timezone

from blog.models import Category, Post

POSTS = [
    ("5 signs your business website needs a redesign", "UI / UX", True,
     "A quick checklist to tell whether your current site is quietly costing you customers — and what to fix first."),
    ("Why UI/UX matters for small businesses", "UI / UX", False,
     "How good interface design directly affects trust and conversion, even on a small budget."),
    ("Getting started with workflow automation", "AI Automation", False,
     "A beginner's look at using AI automation to cut down repetitive admin work for small teams."),
    ("Choosing the right tech stack in 2026", "Web Development", False,
     "A practical, non-technical comparison to help founders make sense of their options."),
    ("Getting found online without a huge ad budget", "Digital Marketing", False,
     "Simple, consistent marketing moves that compound over time for growing businesses."),
    ("Turning a rough idea into a scoped project", "Product Management", False,
     "How we take a client's idea and turn it into something a dev team can actually build."),
    ("What makes a logo actually work", "Graphics Design", False,
     "Beyond looking nice — what a logo needs to do across every place your brand shows up."),
]

BODY = ("This is placeholder article text. Replace it from the admin dashboard.\n\n"
        "Each blank line starts a new paragraph. Add real content, a cover image, and a category, then publish.\n\n") * 3


class Command(BaseCommand):
    help = "Create sample categories and blog posts for previewing the site."

    def handle(self, *args, **opts):
        for title, cat, featured, excerpt in POSTS:
            c, _ = Category.objects.get_or_create(name=cat)
            Post.objects.get_or_create(
                title=title,
                defaults=dict(excerpt=excerpt, body=BODY, category=c, featured=featured,
                              status=Post.PUBLISHED, published_at=timezone.now()),
            )
        self.stdout.write(self.style.SUCCESS(f"{Post.objects.count()} posts ready."))
