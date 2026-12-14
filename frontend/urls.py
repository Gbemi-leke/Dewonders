from django.urls import path
from frontend import views

app_name = 'frontend'

urlpatterns = [
    path('',         views.index,   name='index'),
    path('about/',   views.about,   name='about'),
    path('blog/',   views.blog,   name='blog'),
    path('contact/',   views.contact,   name='contact'),

]
