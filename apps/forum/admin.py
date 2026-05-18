   

from django.contrib import admin

from .models import Answer, Bookmark, Comment, Post, PostTag, Vote


                                                                               
class PostTagInline(admin.TabularInline):
    model = PostTag
    extra = 1
    raw_id_fields = ["tag"]


class AnswerInline(admin.StackedInline):
    model = Answer
    extra = 0
    readonly_fields = ["vote_score", "created_at", "updated_at"]
    fields = ["author", "body", "is_accepted", "vote_score", "created_at"]
    raw_id_fields = ["author"]


                                                                               
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = [
        "title", "author", "category", "status",
        "vote_score", "answer_count", "view_count", "created_at",
    ]
    list_filter = ["status", "category", "is_pinned", "created_at"]
    search_fields = ["title", "body", "author__username"]
    readonly_fields = [
        "slug", "body_html", "vote_score", "view_count",
        "answer_count", "last_activity", "created_at", "updated_at",
    ]
    raw_id_fields = ["author", "accepted_answer"]
    prepopulated_fields = {"slug": ("title",)}
    inlines = [PostTagInline, AnswerInline]
    date_hierarchy = "created_at"
    list_per_page = 25

                                                                           
    actions = ["close_posts", "publish_posts", "pin_posts"]

    @admin.action(description="Close selected posts")
    def close_posts(self, request, queryset):
        count = queryset.update(status=Post.Status.CLOSED)
        self.message_user(request, f"{count} post(s) closed.")

    @admin.action(description="Publish selected posts")
    def publish_posts(self, request, queryset):
        count = queryset.update(status=Post.Status.PUBLISHED)
        self.message_user(request, f"{count} post(s) published.")

    @admin.action(description="Pin selected posts")
    def pin_posts(self, request, queryset):
        count = queryset.update(is_pinned=True)
        self.message_user(request, f"{count} post(s) pinned.")


                                                                               
@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ["__str__", "author", "post", "is_accepted", "vote_score", "created_at"]
    list_filter = ["is_accepted", "created_at"]
    search_fields = ["body", "author__username", "post__title"]
    raw_id_fields = ["author", "post"]
    readonly_fields = ["body_html", "vote_score", "created_at", "updated_at"]


                                                                               
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ["body_short", "author", "content_type", "created_at"]
    list_filter = ["content_type", "created_at"]
    search_fields = ["body", "author__username"]
    raw_id_fields = ["author"]

    @admin.display(description="Comment")
    def body_short(self, obj):
        return obj.body[:80] + "..." if len(obj.body) > 80 else obj.body


                                                                               
@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ["user", "value", "content_type", "object_id", "created_at"]
    list_filter = ["value", "content_type"]
    raw_id_fields = ["user"]


                                                                               
@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ["user", "post", "created_at"]
    raw_id_fields = ["user", "post"]
