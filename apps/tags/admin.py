from django.contrib import admin

from .models import Category, Tag, TagSynonym


class TagSynonymInline(admin.TabularInline):
    model = TagSynonym
    fk_name = "source_tag"
    extra = 0
    raw_id_fields = ["target_tag", "created_by"]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "parent", "order", "is_active", "created_at"]
    list_filter = ["is_active", "parent"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}
    list_editable = ["order", "is_active"]


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ["name", "usage_count", "created_by", "created_at"]
    search_fields = ["name"]
    readonly_fields = ["usage_count"]
    prepopulated_fields = {"slug": ("name",)}
    inlines = [TagSynonymInline]


@admin.register(TagSynonym)
class TagSynonymAdmin(admin.ModelAdmin):
    list_display = ["source_tag", "target_tag", "created_by", "created_at"]
    raw_id_fields = ["source_tag", "target_tag", "created_by"]
