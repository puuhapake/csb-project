from django.db import models
from django.contrib.auth.models import User


class Post(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    body = models.CharField(max_length=256)
    
    def __str__(self):
        return self.body
