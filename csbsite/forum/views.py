from django.http import Http404
from django.shortcuts import render

from .models import Post


def index(request):
    context = { }
    return render(request, "forum/index.html", context)

def view_post(request, post_id):
    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:
        raise Http404("Post not found.")
    
    context = {
        "post": post
    }
    return render(request, "forum/post.html", context)

def delete_post(request, post_id):
    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:
        raise Http404("Post not found.")
    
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
