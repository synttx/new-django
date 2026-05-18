   

from django import forms
from django.conf import settings

from apps.tags.models import Tag

from .models import Answer, Comment, Post


class PostForm(forms.ModelForm):
                                                          

    tag_names = forms.CharField(
        required=False,
        help_text=f"Comma-separated tags (max {getattr(settings, 'FORUM_MAX_TAGS_PER_POST', 5)})",
        widget=forms.TextInput(attrs={
            "placeholder": "python, django, orm",
            "class": "form-control",
            "id": "tag-input",
        }),
    )

    class Meta:
        model = Post
        fields = ["title", "category", "body", "status"]
        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "What's your question?",
                "class": "form-control",
                "autofocus": True,
            }),
            "category": forms.Select(attrs={"class": "form-control"}),
            "body": forms.Textarea(attrs={
                "rows": 15,
                "placeholder": "Describe your question in detail... (Markdown supported)",
                "class": "form-control markdown-input",
                "id": "markdown-editor",
            }),
            "status": forms.Select(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
                                    
        if self.instance.pk:
            self.fields["tag_names"].initial = ", ".join(
                self.instance.tags.values_list("name", flat=True)
            )

    def clean_tag_names(self):
                                           
        raw = self.cleaned_data.get("tag_names", "")
        if not raw.strip():
            return []
        names = [name.strip().lower() for name in raw.split(",") if name.strip()]
        max_tags = getattr(settings, "FORUM_MAX_TAGS_PER_POST", 5)
        if len(names) > max_tags:
            raise forms.ValidationError(f"Maximum {max_tags} tags allowed.")
        return names

    def save_tags(self, post):
                                                                                
        from .models import PostTag

        tag_names = self.cleaned_data.get("tag_names", [])
                         
        PostTag.objects.filter(post=post).delete()
                      
        for name in tag_names:
            from slugify import slugify
            tag, _ = Tag.objects.get_or_create(
                name=name,
                defaults={"slug": slugify(name)},
            )
            PostTag.objects.get_or_create(post=post, tag=tag)


class AnswerForm(forms.ModelForm):
                                        

    class Meta:
        model = Answer
        fields = ["body"]
        widgets = {
            "body": forms.Textarea(attrs={
                "rows": 10,
                "placeholder": "Write your answer... (Markdown supported)",
                "class": "form-control markdown-input",
            }),
        }


class CommentForm(forms.ModelForm):
                              

    class Meta:
        model = Comment
        fields = ["body"]
        widgets = {
            "body": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Add a comment...",
                "class": "form-control",
                "maxlength": "600",
            }),
        }
