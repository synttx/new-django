   

from django.conf import settings
from django.db import models
from django.urls import NoReverseMatch, reverse


                                                                               
class ActiveProfileManager(models.Manager):
                                                

    def get_queryset(self):
        return super().get_queryset().filter(user__is_active=True)


                                                                               
class Profile(models.Model):
           

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    bio = models.TextField(blank=True, default="", help_text="Markdown supported")
    avatar = models.ImageField(
        upload_to="avatars/%Y/%m/",
        blank=True,
        default="",
    )
    reputation = models.PositiveIntegerField(default=0, db_index=True)
    website = models.URLField(blank=True, default="")
    location = models.CharField(max_length=128, blank=True, default="")
    last_activity = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

              
    objects = models.Manager()
    active = ActiveProfileManager()

    class Meta:
        ordering = ["-reputation"]
        verbose_name = "Profile"
        verbose_name_plural = "Profiles"

    def __str__(self):
        return f"Profile: {self.user.username}"

    def get_absolute_url(self):
        try:
            return reverse("accounts:profile", kwargs={"username": self.user.username})
        except NoReverseMatch:
            return reverse("forum:post_list")

                                                                           
    @property
    def rank(self):
                                          
        if self.reputation >= 1000:
            return "gold"
        elif self.reputation >= 500:
            return "silver"
        elif self.reputation >= 100:
            return "bronze"
        return "newcomer"

    @property
    def rank_display(self):
        labels = {
            "gold": "⭐ Gold",
            "silver": "🥈 Silver",
            "bronze": "🥉 Bronze",
            "newcomer": "🆕 Newcomer",
        }
        return labels.get(self.rank, "Newcomer")
