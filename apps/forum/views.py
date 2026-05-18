   

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.contenttypes.models import ContentType
from django.db import transaction
from django.db.models import Exists, F, OuterRef, Subquery
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import NoReverseMatch, reverse, reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import AnswerForm, CommentForm, PostForm
from .models import Answer, Bookmark, Comment, Post, Vote


                                                                               
        
                                                                               
class AuthorOnlyMixin(UserPassesTestMixin):
                                                                 

    def test_func(self):
        obj = self.get_object()
        return obj.author == self.request.user


                                                                               
            
                                                                               
class PostListView(ListView):
           

    model = Post
    template_name = "forum/post_list.html"
    context_object_name = "posts"
    paginate_by = getattr(settings, "FORUM_POSTS_PER_PAGE", 20)

    def get_queryset(self):
        qs = (
            Post.objects
            .filter(status=Post.Status.PUBLISHED)
            .select_related("author", "author__profile", "category")
            .prefetch_related("tags")
        )

                                                                           
        q = self.request.GET.get("q")
        if q:
            qs = qs.search(q)

                                                                           
        tag = self.request.GET.get("tag")
        if tag:
            qs = qs.by_tag(tag)

                                                                           
        cat = self.request.GET.get("category")
        if cat:
            qs = qs.by_category(cat)

                                                                           
        sort = self.request.GET.get("sort", "newest")
        if sort == "votes":
            qs = qs.order_by("-vote_score", "-created_at")
        elif sort == "active":
            qs = qs.order_by("-last_activity")
        elif sort == "unanswered":
            qs = qs.unanswered().order_by("-created_at")
        else:          
            qs = qs.order_by("-is_pinned", "-created_at")

                                                                           
        if self.request.user.is_authenticated:
            qs = qs.annotate(
                is_bookmarked=Exists(
                    Bookmark.objects.filter(
                        post=OuterRef("pk"),
                        user=self.request.user,
                    )
                )
            )

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["current_sort"] = self.request.GET.get("sort", "newest")
        ctx["search_query"] = self.request.GET.get("q", "")
        ctx["current_tag"] = self.request.GET.get("tag", "")
        ctx["current_category"] = self.request.GET.get("category", "")
        return ctx


class PostDetailView(DetailView):
           

    model = Post
    template_name = "forum/post_detail.html"
    context_object_name = "post"

    def get_queryset(self):
        return (
            Post.objects
            .select_related("author", "author__profile", "category")
            .prefetch_related(
                "tags",
                "comments__author",
                "attachment_set",
                "answers__author__profile",
                "answers__comments__author",
                "answers__attachment_set",
            )
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["answer_form"] = AnswerForm()
        ctx["comment_form"] = CommentForm()
        ctx["answers"] = self.object.answers.all()

                                                         
        ctx["post_ct_id"] = ContentType.objects.get_for_model(Post).pk
        ctx["answer_ct_id"] = ContentType.objects.get_for_model(Answer).pk

        if self.request.user.is_authenticated:
                                                       
            post_ct = ContentType.objects.get_for_model(Post)
            user_vote = Vote.objects.filter(
                user=self.request.user,
                content_type=post_ct,
                object_id=self.object.pk,
            ).first()
            ctx["user_post_vote"] = user_vote.value if user_vote else 0

            ctx["is_bookmarked"] = Bookmark.objects.filter(
                user=self.request.user, post=self.object
            ).exists()

                                   
            answer_ct = ContentType.objects.get_for_model(Answer)
            answer_ids = [a.pk for a in ctx["answers"]]
            answer_votes = {
                v.object_id: v.value
                for v in Vote.objects.filter(
                    user=self.request.user,
                    content_type=answer_ct,
                    object_id__in=answer_ids,
                )
            }
            ctx["user_answer_votes"] = answer_votes
        return ctx

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
                                                         
        session_key = f"viewed_post_{self.object.pk}"
        if not request.session.get(session_key, False):
            self.object.increment_views()
            request.session[session_key] = True
        return response


class PostCreateView(LoginRequiredMixin, CreateView):
                            

    model = Post
    form_class = PostForm
    template_name = "forum/post_form.html"

    def form_valid(self, form):
        form.instance.author = self.request.user
        response = super().form_valid(form)
        form.save_tags(self.object)
        messages.success(self.request, "Post created successfully!")
        return response


class PostUpdateView(LoginRequiredMixin, AuthorOnlyMixin, UpdateView):
                        

    model = Post
    form_class = PostForm
    template_name = "forum/post_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        form.save_tags(self.object)
        messages.success(self.request, "Post updated!")
        return response


class PostDeleteView(LoginRequiredMixin, AuthorOnlyMixin, DeleteView):
                          

    model = Post
    template_name = "forum/post_confirm_delete.html"
    success_url = reverse_lazy("forum:post_list")

    def form_valid(self, form):
        messages.success(self.request, "Post deleted.")
        return super().form_valid(form)


                                                                               
              
                                                                               
class AnswerCreateView(LoginRequiredMixin, CreateView):
                                     

    model = Answer
    form_class = AnswerForm

    def form_valid(self, form):
        post = get_object_or_404(Post, pk=self.kwargs["post_pk"])
        form.instance.author = self.request.user
        form.instance.post = post
        messages.success(self.request, "Answer posted!")
        return super().form_valid(form)

    def get_success_url(self):
        try:
            return self.object.get_absolute_url()
        except Exception:
            return reverse("forum:post_list")


class AnswerUpdateView(LoginRequiredMixin, AuthorOnlyMixin, UpdateView):
                          

    model = Answer
    form_class = AnswerForm
    template_name = "forum/answer_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Answer updated!")
        return super().form_valid(form)


class AnswerDeleteView(LoginRequiredMixin, AuthorOnlyMixin, DeleteView):
                            

    model = Answer
    template_name = "forum/answer_confirm_delete.html"

    def get_success_url(self):
        try:
            return self.object.post.get_absolute_url()
        except Exception:
            return reverse("forum:post_list")


                                                                               
               
                                                                               
@login_required
def accept_answer(request, pk):
           
    answer = get_object_or_404(Answer, pk=pk)
    post = answer.post

    if request.user != post.author:
        messages.error(request, "Only the question author can accept an answer.")
        try:
            return redirect(post.get_absolute_url())
        except Exception:
            return redirect("forum:post_list")

    with transaction.atomic():
                                          
        if post.accepted_answer:
            old = post.accepted_answer
            old.is_accepted = False
            old.save(update_fields=["is_accepted"])

        answer.is_accepted = True
        answer.save(update_fields=["is_accepted"])
        post.accepted_answer = answer
        post.save(update_fields=["accepted_answer"])

    messages.success(request, "Answer accepted!")
    try:
        return redirect(answer.get_absolute_url())
    except Exception:
        return redirect("forum:post_list")


                                                                               
                                       
                                                                               
@login_required
def vote_view(request, content_type_id, object_id, value):
           
    if value not in (1, -1):
        return JsonResponse({"error": "Invalid vote value"}, status=400)

    ct = get_object_or_404(ContentType, pk=content_type_id)
    obj = ct.get_object_for_this_type(pk=object_id)

                               
    if hasattr(obj, "author") and obj.author == request.user:
        messages.warning(request, "You cannot vote on your own content.")
        try:
            redirect_url = obj.get_absolute_url() if hasattr(obj, "get_absolute_url") else "/"
        except NoReverseMatch:
            redirect_url = "/"
        return redirect(redirect_url)

    with transaction.atomic():
        vote, created = Vote.objects.get_or_create(
            user=request.user,
            content_type=ct,
            object_id=object_id,
            defaults={"value": value},
        )
        if not created:
            if vote.value == value:
                             
                vote.delete()
            else:
                                       
                vote.value = value
                vote.save(update_fields=["value"])

    try:
        redirect_url = obj.get_absolute_url() if hasattr(obj, "get_absolute_url") else "/"
    except NoReverseMatch:
        redirect_url = "/"
    return redirect(redirect_url)


                                                                               
                              
                                                                               
@login_required
def add_comment(request, content_type_id, object_id):
                                                            
    if request.method != "POST":
        return redirect("forum:post_list")

    ct = get_object_or_404(ContentType, pk=content_type_id)
    obj = ct.get_object_for_this_type(pk=object_id)
    body = request.POST.get("body", "").strip()

    if body:
        Comment.objects.create(
            body=body,
            author=request.user,
            content_type=ct,
            object_id=object_id,
        )
        messages.success(request, "Comment added!")
    else:
        messages.warning(request, "Comment cannot be empty.")

                               
    try:
        if hasattr(obj, "get_absolute_url"):
            return redirect(obj.get_absolute_url())
        elif hasattr(obj, "post"):
            return redirect(obj.post.get_absolute_url())
    except NoReverseMatch:
        pass
    return redirect("forum:post_list")


@login_required
def delete_comment(request, pk):
                             
    comment = get_object_or_404(Comment, pk=pk)
    if comment.author != request.user:
        messages.error(request, "You can only delete your own comments.")
    else:
        comment.delete()
        messages.success(request, "Comment deleted.")
    return redirect(request.META.get("HTTP_REFERER", "/"))


                                                                               
           
                                                                               
@login_required
def toggle_bookmark(request, post_pk):
                                    
    post = get_object_or_404(Post, pk=post_pk)
    bookmark, created = Bookmark.objects.get_or_create(
        user=request.user, post=post
    )
    if not created:
        bookmark.delete()
        messages.info(request, "Bookmark removed.")
    else:
        messages.success(request, "Post bookmarked!")
    try:
        return redirect(post.get_absolute_url())
    except NoReverseMatch:
        return redirect("forum:post_list")


class BookmarkListView(LoginRequiredMixin, ListView):
                                       

    template_name = "forum/bookmark_list.html"
    context_object_name = "bookmarks"
    paginate_by = 20

    def get_queryset(self):
        return (
            Bookmark.objects
            .filter(user=self.request.user)
            .select_related("post__author", "post__category")
            .prefetch_related("post__tags")
            .order_by("-created_at")
        )
