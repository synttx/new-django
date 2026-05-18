   

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.db.models import Count, Sum
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView

from .forms import ProfileForm, RegisterForm


class RegisterView(CreateView):
                                                       

    form_class = RegisterForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("forum:post_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, f"Welcome, {self.object.username}!")
        return response


class ProfileView(DetailView):
           

    model = User
    template_name = "accounts/profile.html"
    context_object_name = "profile_user"
    slug_field = "username"
    slug_url_kwarg = "username"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.object
        ctx["user_posts"] = (
            user.posts
            .filter(status="published")
            .select_related("category")
            .prefetch_related("tags")
            .order_by("-created_at")[:10]
        )
        ctx["user_answers"] = (
            user.answers
            .select_related("post")
            .order_by("-created_at")[:10]
        )
        ctx["stats"] = {
            "post_count": user.posts.filter(status="published").count(),
            "answer_count": user.answers.count(),
            "total_votes": (
                user.posts.aggregate(s=Sum("vote_score"))["s"] or 0
            ) + (
                user.answers.aggregate(s=Sum("vote_score"))["s"] or 0
            ),
        }
        return ctx


class ProfileEditView(LoginRequiredMixin, UpdateView):
                           

    form_class = ProfileForm
    template_name = "accounts/profile_edit.html"

    def get_object(self, queryset=None):
        return self.request.user.profile

    def form_valid(self, form):
        messages.success(self.request, "Profile updated!")
        return super().form_valid(form)

    def get_success_url(self):
        return self.request.user.profile.get_absolute_url()
