from django.shortcuts import get_object_or_404, get_list_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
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

    
    context = {
        "post": post
    }
    return render(request, "forum/delete.html", context)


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
