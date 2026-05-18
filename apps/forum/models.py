   

from datetime import timedelta

from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.urls import NoReverseMatch, reverse
from django.utils import timezone
from slugify import slugify


                                                                               
                                    
                                                                               
class PostQuerySet(models.QuerySet):
                                                     

    def published(self):
        return self.filter(status=Post.Status.PUBLISHED)

    def drafts(self):
        return self.filter(status=Post.Status.DRAFT)

    def by_tag(self, tag_slug):
        return self.filter(tags__slug=tag_slug)

    def by_category(self, category_slug):
        return self.filter(category__slug=category_slug)

    def unanswered(self):
        return self.filter(answer_count=0)

    def trending(self, days=7):
        since = timezone.now() - timedelta(days=days)
        return self.filter(created_at__gte=since).order_by("-vote_score", "-view_count")

    def with_counts(self):
                                                       
        return self.annotate(
            num_answers=models.Count("answers", distinct=True),
            num_bookmarks=models.Count("bookmarks", distinct=True),
        )

    def search(self, query):
                                                                     
        return self.filter(
            models.Q(title__icontains=query) | models.Q(body__icontains=query)
        )


class PublishedManager(models.Manager):
                                                            

    def get_queryset(self):
        return PostQuerySet(self.model, using=self._db).published()


                                                                               
            
                                                                               
class Post(models.Model):
           

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        CLOSED = "closed", "Closed"
        ARCHIVED = "archived", "Archived"

    title = models.CharField(max_length=300, db_index=True)
    slug = models.SlugField(max_length=300, blank=True)
    body = models.TextField(help_text="Markdown supported")
    body_html = models.TextField(
        blank=True, default="", editable=False,
        help_text="Auto-rendered HTML from markdown body",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
    )
    category = models.ForeignKey(
        "tags.Category",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="posts",
    )
    tags = models.ManyToManyField(
        "tags.Tag",
        through="PostTag",
        related_name="posts",
        blank=True,
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PUBLISHED,
        db_index=True,
    )
    accepted_answer = models.OneToOneField(
        "Answer",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="accepted_for_post",
    )

                                                                       
    view_count = models.PositiveIntegerField(default=0)
    vote_score = models.IntegerField(default=0)
    answer_count = models.PositiveIntegerField(default=0)

    is_pinned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_activity = models.DateTimeField(auto_now_add=True, db_index=True)

                                                                           
    comments = GenericRelation("Comment")
    votes = GenericRelation("Vote")
    attachment_set = GenericRelation("attachments.Attachment")

                                                                           
    objects = PostQuerySet.as_manager()
    published = PublishedManager()

    class Meta:
        ordering = ["-is_pinned", "-created_at"]
        verbose_name = "Post"
        verbose_name_plural = "Posts"
        indexes = [
            models.Index(fields=["-created_at", "status"]),
            models.Index(fields=["-vote_score"]),
            models.Index(fields=["-last_activity"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug or " " in self.slug:
            self.slug = slugify(self.slug or self.title)[:280] or "post"
                                
        self.body_html = render_markdown(self.body)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        try:
            return reverse("forum:post_detail", kwargs={"pk": self.pk, "slug": self.slug})
        except NoReverseMatch:
            return reverse("forum:post_list")

    def increment_views(self):
                                                       
        Post.objects.filter(pk=self.pk).update(view_count=models.F("view_count") + 1)


                                                                               
                                             
                                                                               
class PostTag(models.Model):
           

    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    tag = models.ForeignKey("tags.Tag", on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["post", "tag"], name="unique_post_tag"),
        ]
        verbose_name = "Post Tag"
        verbose_name_plural = "Post Tags"

    def __str__(self):
        return f"{self.post.title} — {self.tag.name}"


                                                                               
              
                                                                               
class Answer(models.Model):
                                                            

    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="answers")
    body = models.TextField(help_text="Markdown supported")
    body_html = models.TextField(blank=True, default="", editable=False)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="answers",
    )
    is_accepted = models.BooleanField(default=False)
    vote_score = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

                                                                           
    comments = GenericRelation("Comment")
    votes = GenericRelation("Vote")
    attachment_set = GenericRelation("attachments.Attachment")

    class Meta:
        ordering = ["-is_accepted", "-vote_score", "created_at"]
        verbose_name = "Answer"
        verbose_name_plural = "Answers"

    def __str__(self):
        return f"Answer by {self.author.username} on '{self.post.title}'"

    def save(self, *args, **kwargs):
        self.body_html = render_markdown(self.body)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        try:
            return self.post.get_absolute_url() + f"#answer-{self.pk}"
        except Exception:
            return reverse("forum:post_list")


                                                                               
                                                         
                                                                               
class Comment(models.Model):
           

    body = models.TextField(max_length=600)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
    )
                                                                           
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = "Comment"
        verbose_name_plural = "Comments"
        indexes = [
            models.Index(fields=["content_type", "object_id"]),
        ]

    def __str__(self):
        return f"Comment by {self.author.username}: {self.body[:50]}"


                                                                               
                                                               
                                                                               
class Vote(models.Model):
           

    UPVOTE = 1
    DOWNVOTE = -1
    VOTE_CHOICES = [
        (UPVOTE, "Upvote"),
        (DOWNVOTE, "Downvote"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="votes",
    )
    value = models.SmallIntegerField(choices=VOTE_CHOICES)

                                                                           
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Vote"
        verbose_name_plural = "Votes"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "content_type", "object_id"],
                name="unique_vote_per_object",
            ),
            models.CheckConstraint(
                condition=models.Q(value__in=[1, -1]),
                name="vote_value_valid",
            ),
        ]
        indexes = [
            models.Index(fields=["content_type", "object_id"]),
        ]

    def __str__(self):
        label = "↑" if self.value == self.UPVOTE else "↓"
        return f"{label} by {self.user.username}"


                                                                               
          
                                                                               
class Bookmark(models.Model):
                                                    

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="bookmarks")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "post"], name="unique_bookmark"
            ),
        ]

    def __str__(self):
        return f"{self.user.username} ★ {self.post.title}"


                                                                               
                            
                                                                               
def render_markdown(text):
           
    import bleach
    import markdown as md

    html = md.markdown(
        text,
        extensions=[
            "markdown.extensions.fenced_code",
            "markdown.extensions.tables",
            "markdown.extensions.codehilite",
            "markdown.extensions.toc",
            "markdown.extensions.nl2br",
        ],
    )
    allowed_tags = [
        "p", "br", "h1", "h2", "h3", "h4", "h5", "h6",
        "strong", "em", "a", "ul", "ol", "li",
        "code", "pre", "blockquote", "hr", "img",
        "table", "thead", "tbody", "tr", "th", "td",
        "div", "span",
    ]
    allowed_attrs = {
        "a": ["href", "title", "rel"],
        "img": ["src", "alt", "title"],
        "code": ["class"],
        "div": ["class"],
        "span": ["class"],
        "td": ["align"],
        "th": ["align"],
    }
    return bleach.clean(html, tags=allowed_tags, attributes=allowed_attrs)
