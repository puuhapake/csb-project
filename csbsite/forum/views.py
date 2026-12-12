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
