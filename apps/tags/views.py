                 

from django.db.models import Count
from django.views.generic import DetailView, ListView

from .models import Category, Tag


class CategoryListView(ListView):
    model = Category
    template_name = "tags/category_list.html"
    context_object_name = "categories"

    def get_queryset(self):
        return (
            Category.active.root_categories()
            .prefetch_related("children")
            .annotate(post_count=Count("posts"))
        )


class CategoryDetailView(DetailView):
    model = Category
    template_name = "tags/category_detail.html"
    context_object_name = "category"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["posts"] = (
            self.object.posts
            .filter(status="published")
            .select_related("author", "category")
            .prefetch_related("tags")
            .order_by("-created_at")
        )
        ctx["subcategories"] = self.object.children.filter(is_active=True)
        return ctx


class TagListView(ListView):
    model = Tag
    template_name = "tags/tag_list.html"
    context_object_name = "tags"
    paginate_by = 50

    def get_queryset(self):
        return Tag.objects.annotate(post_count=Count("posts")).order_by("-post_count")


class TagDetailView(DetailView):
    model = Tag
    template_name = "tags/tag_detail.html"
    context_object_name = "tag"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["posts"] = (
            self.object.posts
            .filter(status="published")
            .select_related("author", "category")
            .prefetch_related("tags")
            .order_by("-created_at")
        )
        return ctx
