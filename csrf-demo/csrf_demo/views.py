from django.shortcuts import render


def index(request):
    return render(request, "csrf_demo/index.html")
