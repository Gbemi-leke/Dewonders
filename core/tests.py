import io

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from blog.models import Category, Post
from core.models import Enquiry, MediaUpload

User = get_user_model()


def png_bytes():
    buf = io.BytesIO()
    Image.new("RGB", (10, 10), "red").save(buf, "PNG")
    return buf.getvalue()


class PublicSiteTests(TestCase):
    def setUp(self):
        cat = Category.objects.create(name="UI / UX")
        self.pub = Post.objects.create(title="Live post", excerpt="x", body="a\n\nb", category=cat,
                                       status=Post.PUBLISHED, featured=True)
        self.draft = Post.objects.create(title="Secret draft", excerpt="x", body="a", status=Post.DRAFT)

    def test_pages_load(self):
        for name in ("core:home", "core:about", "core:contact", "blog:list"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_blog_lists_only_published(self):
        r = self.client.get(reverse("blog:list"))
        self.assertContains(r, "Live post")
        self.assertNotContains(r, "Secret draft")

    def test_detail_and_draft_visibility(self):
        self.assertEqual(self.client.get(self.pub.get_absolute_url()).status_code, 200)
        self.assertEqual(self.client.get(self.draft.get_absolute_url()).status_code, 404)
        staff = User.objects.create_user("s", "s@x.com", "pw12345!", is_staff=True)
        self.client.force_login(staff)
        self.assertEqual(self.client.get(self.draft.get_absolute_url()).status_code, 200)

    def test_contact_saves_enquiry(self):
        r = self.client.post(reverse("core:contact"), {
            "name": "Ada", "email": "ada@x.com", "phone": "+234", "topic": "training", "message": "Teach me"}, follow=True)
        self.assertEqual(Enquiry.objects.count(), 1)
        self.assertContains(r, "message has been sent")

    def test_contact_honeypot_blocks_bots(self):
        self.client.post(reverse("core:contact"), {
            "name": "Bot", "email": "b@x.com", "topic": "general", "message": "spam", "website": "http://spam"})
        self.assertEqual(Enquiry.objects.count(), 0)

    def test_contact_validation(self):
        r = self.client.post(reverse("core:contact"), {"name": "", "email": "bad", "message": ""})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Enquiry.objects.count(), 0)


class PanelTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user("boss", "boss@x.com", "pw12345!", is_staff=True)
        self.plain = User.objects.create_user("user", "u@x.com", "pw12345!")

    def test_panel_requires_login(self):
        for name in ("panel:dashboard", "panel:posts", "panel:media", "panel:enquiries", "panel:categories", "panel:post_new"):
            r = self.client.get(reverse(name))
            self.assertEqual(r.status_code, 302, name)
            self.assertIn("/panel/login/", r["Location"])

    def test_non_staff_cannot_enter(self):
        self.client.force_login(self.plain)
        self.assertEqual(self.client.get(reverse("panel:dashboard")).status_code, 302)

    def test_login_with_email_and_username(self):
        for ident in ("boss@x.com", "boss"):
            self.client.logout()
            r = self.client.post(reverse("panel:login"), {"username": ident, "password": "pw12345!"})
            self.assertRedirects(r, reverse("panel:dashboard"), msg_prefix=ident)

    def test_login_rejects_bad_password_and_non_staff(self):
        r = self.client.post(reverse("panel:login"), {"username": "boss", "password": "nope"})
        self.assertEqual(r.status_code, 200)
        r = self.client.post(reverse("panel:login"), {"username": "user", "password": "pw12345!"})
        self.assertContains(r, "does not have dashboard access")

    def test_post_crud(self):
        self.client.force_login(self.staff)
        r = self.client.post(reverse("panel:post_new"), {
            "title": "Hello World", "excerpt": "Short", "body": "Body text", "status": "published"})
        self.assertRedirects(r, reverse("panel:posts"))
        p = Post.objects.get()
        self.assertEqual(p.slug, "hello-world")
        self.assertEqual(p.author, self.staff)
        self.assertIsNotNone(p.published_at)
        r = self.client.post(reverse("panel:post_edit", args=[p.pk]), {
            "title": "Hello Again", "excerpt": "Short", "body": "Body", "status": "draft", "featured": "on"})
        self.assertRedirects(r, reverse("panel:posts"))
        p.refresh_from_db()
        self.assertEqual((p.title, p.status, p.featured), ("Hello Again", "draft", True))
        self.client.post(reverse("panel:post_delete", args=[p.pk]))
        self.assertEqual(Post.objects.count(), 0)

    def test_delete_requires_post(self):
        self.client.force_login(self.staff)
        p = Post.objects.create(title="T", excerpt="e", body="b")
        self.client.get(reverse("panel:post_delete", args=[p.pk]))
        self.assertEqual(Post.objects.count(), 1)

    def test_duplicate_titles_get_unique_slugs(self):
        a = Post.objects.create(title="Same", excerpt="e", body="b")
        b = Post.objects.create(title="Same", excerpt="e", body="b")
        self.assertNotEqual(a.slug, b.slug)

    def test_media_upload_and_delete(self):
        import tempfile
        with override_settings(MEDIA_ROOT=tempfile.mkdtemp()):
            self.client.force_login(self.staff)
            f = SimpleUploadedFile("t.png", png_bytes(), content_type="image/png")
            r = self.client.post(reverse("panel:media"), {"title": "Test", "file": f})
            self.assertRedirects(r, reverse("panel:media"))
            m = MediaUpload.objects.get()
            self.assertEqual(m.uploaded_by, self.staff)
            bad = SimpleUploadedFile("x.png", b"not an image", content_type="image/png")
            self.client.post(reverse("panel:media"), {"title": "Bad", "file": bad})
            self.assertEqual(MediaUpload.objects.count(), 1)
            self.client.post(reverse("panel:media_delete", args=[m.pk]))
            self.assertEqual(MediaUpload.objects.count(), 0)

    def test_enquiry_toggle_and_delete(self):
        self.client.force_login(self.staff)
        e = Enquiry.objects.create(name="A", email="a@x.com", message="hi")
        self.client.post(reverse("panel:enquiry_toggle", args=[e.pk]))
        e.refresh_from_db(); self.assertTrue(e.is_read)
        self.assertContains(self.client.get(reverse("panel:enquiries")), "A")
        self.client.post(reverse("panel:enquiry_delete", args=[e.pk]))
        self.assertEqual(Enquiry.objects.count(), 0)

    def test_dashboard_with_authorless_post(self):
        # seeded/demo posts have no author; dashboard must still render
        Post.objects.create(title="No author", excerpt="e", body="b", status=Post.PUBLISHED)
        self.client.force_login(self.staff)
        r = self.client.get(reverse("panel:dashboard"))
        self.assertContains(r, "No author")

    def test_category_add_delete_and_dashboard(self):
        self.client.force_login(self.staff)
        self.client.post(reverse("panel:categories"), {"name": "Branding"})
        c = Category.objects.get()
        self.assertEqual(c.slug, "branding")
        self.assertEqual(self.client.get(reverse("panel:dashboard")).status_code, 200)
        self.client.post(reverse("panel:category_delete", args=[c.pk]))
        self.assertEqual(Category.objects.count(), 0)

    def test_logout_is_post(self):
        self.client.force_login(self.staff)
        self.client.post(reverse("panel:logout"))
        self.assertEqual(self.client.get(reverse("panel:dashboard")).status_code, 302)
