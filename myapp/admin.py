from django.contrib import admin
from .models import Profile, Post, Tag
#Registering the models
admin.site.register(Profile)
admin.site.register(Post)
admin.site.register(Tag)

