from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, ListView, UpdateView

from blog.models import Category, Post
from core.models import Enquiry, MediaUpload

from .forms import CategoryForm, MediaForm, PostForm, ProfileForm, StaffAuthForm, StaffPasswordForm

staff_required = user_passes_test(lambda u: u.is_active and u.is_staff, login_url="panel:login")


class StaffMixin(UserPassesTestMixin):
    login_url = reverse_lazy("panel:login")

    def test_func(self):
        u = self.request.user
        return u.is_authenticated and u.is_active and u.is_staff


class PanelLogin(LoginView):
    template_name = "panel/login.html"
    authentication_form = StaffAuthForm
    redirect_authenticated_user = True


@staff_required
def dashboard(request):
    ctx = {
        "nav": "dashboard",
        "post_count": Post.objects.count(),
        "published_count": Post.objects.filter(status=Post.PUBLISHED).count(),
        "media_count": MediaUpload.objects.count(),
        "unread_count": Enquiry.objects.filter(is_read=False).count(),
        "enquiry_count": Enquiry.objects.count(),
        "recent_media": MediaUpload.objects.all()[:7],
        "recent_enquiries": Enquiry.objects.all()[:5],
        "recent_posts": Post.objects.select_related("author")[:5],
    }
    return render(request, "panel/dashboard.html", ctx)


# ---------------- posts ----------------
class PostList(StaffMixin, ListView):
    model = Post
    template_name = "panel/post_list.html"
    context_object_name = "posts"
    paginate_by = 15

    def get_queryset(self):
        qs = Post.objects.select_related("author", "category")
        s = self.request.GET.get("status")
        if s in (Post.DRAFT, Post.PUBLISHED):
            qs = qs.filter(status=s)
        return qs

    def get_context_data(self, **kw):
        return super().get_context_data(nav="posts", status=self.request.GET.get("status", ""), **kw)


class PostCreate(StaffMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = "panel/post_form.html"
    success_url = reverse_lazy("panel:posts")

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, "Post saved.")
        return super().form_valid(form)

    def get_context_data(self, **kw):
        return super().get_context_data(nav="posts", heading="New blog post", **kw)


class PostUpdate(StaffMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = "panel/post_form.html"
    success_url = reverse_lazy("panel:posts")

    def form_valid(self, form):
        messages.success(self.request, "Post updated.")
        return super().form_valid(form)

    def get_context_data(self, **kw):
        return super().get_context_data(nav="posts", heading="Edit post", **kw)


class PostDelete(StaffMixin, View):
    def post(self, request, pk):
        get_object_or_404(Post, pk=pk).delete()
        messages.success(request, "Post deleted.")
        return redirect("panel:posts")


# ---------------- media ----------------
class MediaView(StaffMixin, View):
    def get(self, request):
        return self._render(request, MediaForm())

    def post(self, request):
        form = MediaForm(request.POST, request.FILES)
        if form.is_valid():
            m = form.save(commit=False)
            m.uploaded_by = request.user
            m.save()
            messages.success(request, "Image uploaded.")
            return redirect("panel:media")
        return self._render(request, form)

    def _render(self, request, form):
        return render(request, "panel/media.html", {"nav": "media", "form": form, "items": MediaUpload.objects.all()})


class MediaDelete(StaffMixin, View):
    def post(self, request, pk):
        item = get_object_or_404(MediaUpload, pk=pk)
        item.file.delete(save=False)
        item.delete()
        messages.success(request, "Image deleted.")
        return redirect("panel:media")


# ---------------- enquiries ----------------
class EnquiryList(StaffMixin, ListView):
    model = Enquiry
    template_name = "panel/enquiries.html"
    context_object_name = "enquiries"
    paginate_by = 20

    def get_context_data(self, **kw):
        return super().get_context_data(nav="enquiries", **kw)


class EnquiryToggle(StaffMixin, View):
    def post(self, request, pk):
        e = get_object_or_404(Enquiry, pk=pk)
        e.is_read = not e.is_read
        e.save(update_fields=["is_read"])
        return redirect("panel:enquiries")


class EnquiryDelete(StaffMixin, View):
    def post(self, request, pk):
        get_object_or_404(Enquiry, pk=pk).delete()
        messages.success(request, "Enquiry deleted.")
        return redirect("panel:enquiries")


# ---------------- categories ----------------
class CategoryView(StaffMixin, View):
    def get(self, request):
        return self._render(request, CategoryForm())

    def post(self, request):
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Category added.")
            return redirect("panel:categories")
        return self._render(request, form)

    def _render(self, request, form):
        return render(request, "panel/categories.html", {"nav": "categories", "form": form, "items": Category.objects.all()})


class CategoryDelete(StaffMixin, View):
    def post(self, request, pk):
        get_object_or_404(Category, pk=pk).delete()
        messages.success(request, "Category deleted.")
        return redirect("panel:categories")


@staff_required
def account(request):
    """Profile details and password change on one page."""
    profile = ProfileForm(instance=request.user)
    password = StaffPasswordForm(request.user)
    if request.method == "POST":
        if "save_profile" in request.POST:
            profile = ProfileForm(request.POST, instance=request.user)
            if profile.is_valid():
                profile.save()
                messages.success(request, "Profile updated.")
                return redirect("panel:account")
        elif "change_password" in request.POST:
            password = StaffPasswordForm(request.user, request.POST)
            if password.is_valid():
                user = password.save()
                update_session_auth_hash(request, user)  # keep the user signed in
                messages.success(request, "Password changed.")
                return redirect("panel:account")
    return render(request, "panel/account.html", {"nav": "account", "profile": profile, "password": password})
