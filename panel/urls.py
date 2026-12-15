from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = "panel"

urlpatterns = [
    path("login/", views.PanelLogin.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("", views.dashboard, name="dashboard"),
    path("account/", views.account, name="account"),

    path("posts/", views.PostList.as_view(), name="posts"),
    path("posts/new/", views.PostCreate.as_view(), name="post_new"),
    path("posts/<int:pk>/edit/", views.PostUpdate.as_view(), name="post_edit"),
    path("posts/<int:pk>/delete/", views.PostDelete.as_view(), name="post_delete"),

    path("media/", views.MediaView.as_view(), name="media"),
    path("media/<int:pk>/delete/", views.MediaDelete.as_view(), name="media_delete"),

    path("enquiries/", views.EnquiryList.as_view(), name="enquiries"),
    path("enquiries/<int:pk>/toggle/", views.EnquiryToggle.as_view(), name="enquiry_toggle"),
    path("enquiries/<int:pk>/delete/", views.EnquiryDelete.as_view(), name="enquiry_delete"),

    path("categories/", views.CategoryView.as_view(), name="categories"),
    path("categories/<int:pk>/delete/", views.CategoryDelete.as_view(), name="category_delete"),
]
