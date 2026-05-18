   

from django.db.models import Count

from .models import Category, Tag


def popular_tags(request):
                                                                
    return {
        "popular_tags": Tag.objects.order_by("-usage_count")[:15],
    }


def categories_tree(request):
                                                          
    return {
        "nav_categories": (
            Category.active.root_categories()
            .prefetch_related("children")
            .annotate(post_count=Count("posts"))
        ),
    }
