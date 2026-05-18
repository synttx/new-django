   

from django.conf import settings
from django.db import models
from django.urls import NoReverseMatch, reverse
from slugify import slugify


                                                                               
class ActiveCategoryManager(models.Manager):
                                        

    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)

    def root_categories(self):
                                               
        return self.get_queryset().filter(parent__isnull=True)


                                                                              
class Category(models.Model):
           

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    description = models.TextField(blank=True, default="")
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
    )
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

              
    objects = models.Manager()
    active = ActiveCategoryManager()

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        constraints = [
            models.UniqueConstraint(fields=["name"], name="unique_category_name"),
        ]

    def __str__(self):
        return self.full_path

    def save(self, *args, **kwargs):
        if not self.slug or " " in self.slug:
            self.slug = slugify(self.slug or self.name) or "category"
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        try:
            return reverse("tags:category_detail", kwargs={"slug": self.slug})
        except NoReverseMatch:
            return reverse("tags:category_list")

    @property
    def full_path(self):
                                                                              
        parts = [self.name]
        parent = self.parent
        while parent is not None:
            parts.insert(0, parent.name)
            parent = parent.parent
        return " › ".join(parts)

    def get_descendants(self):
                                                        
        descendants = []
        for child in self.children.filter(is_active=True):
            descendants.append(child)
            descendants.extend(child.get_descendants())
        return descendants


                                                                               
class Tag(models.Model):
           

    name = models.CharField(max_length=50, unique=True, db_index=True)
    slug = models.SlugField(max_length=50, unique=True, blank=True)
    description = models.TextField(blank=True, default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_tags",
    )
    usage_count = models.PositiveIntegerField(default=0, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-usage_count", "name"]
        verbose_name = "Tag"
        verbose_name_plural = "Tags"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug or " " in self.slug:
            self.slug = slugify(self.slug or self.name) or "tag"
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        try:
            return reverse("tags:tag_detail", kwargs={"slug": self.slug})
        except NoReverseMatch:
            return reverse("tags:tag_list")


                                                                               
class TagSynonym(models.Model):
           

    source_tag = models.ForeignKey(
        Tag, on_delete=models.CASCADE, related_name="synonyms_from"
    )
    target_tag = models.ForeignKey(
        Tag, on_delete=models.CASCADE, related_name="synonyms_to"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="+",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Tag Synonym"
        verbose_name_plural = "Tag Synonyms"
        constraints = [
            models.UniqueConstraint(
                fields=["source_tag", "target_tag"],
                name="unique_tag_synonym",
            ),
        ]

    def __str__(self):
        return f"{self.source_tag} → {self.target_tag}"
