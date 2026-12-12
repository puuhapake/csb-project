from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('post/<int:post_id>', views.view_post, name='post'),
    path('delete/<int:post_id>', views.delete_post, name='delete'),
]