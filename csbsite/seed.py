from django.contrib.auth.models import User

from forum.models import Post


bob = User.objects.create_user(username="bob", password="squarepants")
alice = User.objects.create_user(username="alice", password="redqueen")

Post.objects.create(owner=bob, body="This is a test post.")
Post.objects.create(owner=alice, body="Hi everybody!")
