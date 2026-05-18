from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "reputation", "rank", "location", "created_at"]
    list_filter = ["created_at"]
    search_fields = ["user__username", "user__email", "location"]
    readonly_fields = ["reputation", "created_at", "last_activity"]
    raw_id_fields = ["user"]
