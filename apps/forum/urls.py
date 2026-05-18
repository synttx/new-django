from django.urls import path

from . import views

app_name = "forum"

urlpatterns = [
                                                                            
    path("", views.PostListView.as_view(), name="post_list"),
    path("ask/", views.PostCreateView.as_view(), name="post_create"),
    path("post/<int:pk>-<slug:slug>/", views.PostDetailView.as_view(), name="post_detail"),
    path("post/<int:pk>/edit/", views.PostUpdateView.as_view(), name="post_update"),
    path("post/<int:pk>/delete/", views.PostDeleteView.as_view(), name="post_delete"),

                                                                           
    path("post/<int:post_pk>/answer/", views.AnswerCreateView.as_view(), name="answer_create"),
    path("answer/<int:pk>/edit/", views.AnswerUpdateView.as_view(), name="answer_update"),
    path("answer/<int:pk>/delete/", views.AnswerDeleteView.as_view(), name="answer_delete"),
    path("answer/<int:pk>/accept/", views.accept_answer, name="answer_accept"),

                                                                           
    path(
        "vote/<int:content_type_id>/<int:object_id>/<int:value>/",
        views.vote_view,
        name="vote",
    ),

                                                                           
    path(
        "comment/<int:content_type_id>/<int:object_id>/add/",
        views.add_comment,
        name="comment_add",
    ),
    path("comment/<int:pk>/delete/", views.delete_comment, name="comment_delete"),

                                                                           
    path("post/<int:post_pk>/bookmark/", views.toggle_bookmark, name="toggle_bookmark"),
    path("bookmarks/", views.BookmarkListView.as_view(), name="bookmark_list"),
]
