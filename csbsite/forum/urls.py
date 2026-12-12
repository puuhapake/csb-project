from django.urls import path

from . import views


app_name = 'forum'
urlpatterns = [
    path('', views.index, name='index'),
    path('post/<int:post_id>', views.view_post, name='post'),
    path('delete/<int:post_id>', views.delete_post, name='delete'),
    path('create', views.create_post, name='create'),
    path('register', views.register_page, name='register'),
    path('create_user', views.create_user, name='create_user'),
    path('login', views.login_view, name='login'),
    path('auth_user', views.auth_user, name='auth_user'),
    path('logout', views.logout_user, name='logout'),
    path('myaccount', views.manage_account, name='account'),
    path('change_password', views.change_password, name='change_password'),
]
