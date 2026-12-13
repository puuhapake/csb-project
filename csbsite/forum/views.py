from django.shortcuts import get_object_or_404, get_list_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.contrib.auth import logout, authenticate, login
from django.contrib.auth.models import User
from django.contrib.auth.hashers import BasePasswordHasher
from django.db import IntegrityError
from django.core.exceptions import ValidationError, PermissionDenied

from .models import Post


def index(request):
    query = request.GET.get("q", "")

    posts = Post.objects.raw(
        f"SELECT * FROM forum_post WHERE body LIKE '%{query}%'"
    )
    # Injection example: ' UNION SELECT 999, password, id FROM auth_user;--

# A03:2021 CWE-89 Improper Neutralization of Special Elements used in 
# an SQL Command ('SQL Injection')

# To fix, replace with
#    posts = Post.objects.raw(
#        "SELECT * FROM forum_post WHERE body LIKE %s",
#        [f"%{query}%"]
#    )

# OR, better yet, Django's own ORM:
#    posts = Post.objects.filter(body__icontains=query)

    context = {
        "posts": posts,
        "query": query
    }

    return render(request, "forum/index.html", context)

def view_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    context = {
        "post": post
    }

    return render(request, "forum/post.html", context)

@require_POST
def create_post(request):
    content = request.POST.get("content")
    if not content:
        messages.error(request, "Post cannot be empty.")
        return redirect("forum:index")

    if not request.user.is_authenticated:
        return redirect("forum:login")

    try:
        post = Post(owner=request.user, body=content)
        post.full_clean()
        post.save()
    except ValidationError:
        messages.error(request, "Post is too long.")
        return redirect("forum:index")

    return redirect("forum:index")

def register_page(request):
    if request.user.is_authenticated:
        messages.error(request, "You are already logged in!")
        return redirect("forum:index")

    context = { }
    return render(request, "forum/register.html", context)

# Password validation could be expanded upon.
def _validate_password(username, password, password2):
    if not username or not password or not password2:
        return (False, "Please fill in all required fields.")

    if password != password2:
        return (False, "Passwords do not match.")

    if len(password) < 8:
        return (False, "Password must be at least 8 characters long.")
    
    if username.lower() == password.lower():
        return (False, "Username and password are too similar.")
    
    return (True, "")

@require_POST
def create_user(request):
    username = request.POST.get("username")
    password1 = request.POST.get("password1")
    password2 = request.POST.get("password2")
    
    password_valid, msg = _validate_password(username, password1, password2)
    if not password_valid:
        messages.error(request, msg)
        return redirect("forum:register")
    
    try:
        user = User.objects.create_user(username=username, password=password1)
        login(request, user)
        return redirect("forum:index")
    except IntegrityError:
        messages.error(request, "Failed to register user.")
        return redirect("forum:register")

def login_view(request):
    return render(request, "forum/login.html")

@require_POST
def auth_user(request):
    username = request.POST.get("username")
    password = request.POST.get("password")

    if not username or not password:
        messages.error(request, "Please provide a username or password.")
        return redirect("forum:login")

    user = authenticate(request, username=username, password=password)
    if user is not None:
        login(request, user)
        return redirect("forum:index")

    messages.error(request, "Incorrect credentials.")
    return redirect("forum:login")

def logout_user(request):
    logout(request)
    return redirect("forum:index")

def manage_account(request):
    if not request.user.is_authenticated:
        messages.error(request, "You must be logged in to do that.")
        return redirect("forum:index")
    
    return render(request, "forum/account.html")

@require_POST
def change_password(request):
    if not request.user.is_authenticated:
        messages.error(request, "You must be logged in to do that.")
        return redirect("forum:index")
    
    username = request.user.username
    password1 = request.POST.get("password1")
    password2 = request.POST.get("password2")

    password_valid, msg = _validate_password(username, password1, password2)
    if not password_valid:
        messages.error(request, msg)
        return redirect("forum:account")
    
    if request.user.check_password(password1):
        messages.error(request, "New password cannot be the same as old password.")
        return redirect("forum:account")

#   A07:2021 CWE-620 Unverified Password Change
#   Fix: require and validate old password

#    old_password = request.POST.get("old_password")
#    if not request.user.check_password(old_password):
#        messages.error(request, "Incorrect password.")
#        return redirect("forum:account")

    request.user.set_password(password1)
    request.user.save()
    
    logout(request)
    messages.success(request, "Your password was changed.")

    return redirect("forum:login")

# CSRF - to fix, remove the exempt decorator and replace with require_POST.
@csrf_exempt
#@require_POST
def delete_post(request, post_id):
    if not request.user.is_authenticated:
        raise PermissionDenied

    post = get_object_or_404(Post, id=post_id)

#   A01:2021 CWE-639 Authorization Bypass Through User-Controlled Key
#   Fix: check that the user owns the post on the backend

#    if post.owner != request.user:
#        raise PermissionDenied
    
    post.delete()
    return redirect("forum:index")


# A02:2021 CWE-261 Weak Encoding for Password
# Fix in csbsite/settings.py
class CustomHasher(BasePasswordHasher):
    algorithm = "custom"

    def encode(self, password, salt):
        return f"custom${password[::-1]}"

    def verify(self, password, encoded):
        return password == encoded.split("$", 1)[1][::-1]

    def safe_summary(self, encoded):
        return {"algorithm": self.algorithm}

    def harden_runtime(self, password, encoded):
        pass
