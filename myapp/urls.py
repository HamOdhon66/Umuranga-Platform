from django.urls import path
from . import views

urlpatterns=[
    #paths
    path("", views.home, name="learning_home"),
    # One-to-One: User <-> Profile
    path("users/", views.user_list, name="user_list"),
    path("profile/create/<int:user_id>/",   views.profile_create, name="profile_create"),
    path("profile/<int:pk>/", views.profile_detail, name="profile_detail"),
    path("profile/<int:pk>/update/", views.profile_update, name="profile_update"),
    path("profile/<int:pk>/delete/", views.profile_delete, name="profile_delete"),
    # One-to-Many: User -> Posts
    path("posts/", views.post_list, name="post_list"),
    path("posts/<int:pk>/", views.post_detail, name="post_detail"),
    path("users/<int:user_id>/posts/", views.user_posts, name="user_posts"),
    path("users/<int:user_id>/posts/add/", views.post_create, name="post_create"),
    path("posts/<int:pk>/update/", views.post_update, name="post_update"),
    path("posts/<int:pk>/delete/", views.post_delete, name="post_delete"),
    # Many-to-Many: Post <-> Tag
    path("tags/", views.tag_list, name="tag_list"),
    path("tags/add/", views.tag_create, name="tag_create"),
    path("tags/<int:pk>/", views.tag_detail, name="tag_detail"),    
    ]
