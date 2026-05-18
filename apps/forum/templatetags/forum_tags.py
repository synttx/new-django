from django import template
from django.urls import NoReverseMatch, reverse

register = template.Library()

@register.simple_tag
def safe_url(viewname, *args, **kwargs):
           
    try:
        return reverse(viewname, args=args, kwargs=kwargs)
    except NoReverseMatch:
                                                         
        try:
            if ":" in viewname:
                app_name = viewname.split(":")[0]
                if app_name == "forum":
                    return reverse("forum:post_list")
                elif app_name == "tags":
                    return reverse("tags:tag_list")
                elif app_name == "accounts":
                    return reverse("accounts:login")
            return reverse("forum:post_list")
        except NoReverseMatch:
            return "#"
