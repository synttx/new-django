   

from django.db.models import F
from django.db.models.functions import Greatest
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Answer, PostTag, Vote


                                                                               
@receiver(post_save, sender=Answer)
def answer_created(sender, instance, created, **kwargs):
                                                               
    if created:
        from .models import Post

        Post.objects.filter(pk=instance.post_id).update(
            answer_count=F("answer_count") + 1,
            last_activity=instance.created_at,
        )


@receiver(post_delete, sender=Answer)
def answer_deleted(sender, instance, **kwargs):
                                                         
    from .models import Post

    Post.objects.filter(pk=instance.post_id).update(
        answer_count=F("answer_count") - 1,
    )


                                                                              
@receiver(post_save, sender=Vote)
def vote_saved(sender, instance, created, **kwargs):
                                                                 
    if created:
        obj = instance.content_object
        if hasattr(obj, "vote_score"):
            type(obj).objects.filter(pk=obj.pk).update(
                vote_score=F("vote_score") + instance.value
            )
                                  
        if hasattr(obj, "author"):
            from apps.accounts.models import Profile

            reputation_delta = 10 if instance.value == 1 else -2
            Profile.objects.filter(user=obj.author).update(
                reputation=Greatest(F("reputation") + reputation_delta, 0)
            )


@receiver(post_delete, sender=Vote)
def vote_removed(sender, instance, **kwargs):
                                                            
    obj = instance.content_object
    if obj and hasattr(obj, "vote_score"):
        type(obj).objects.filter(pk=obj.pk).update(
            vote_score=F("vote_score") - instance.value
        )
    if obj and hasattr(obj, "author"):
        from apps.accounts.models import Profile

        reputation_delta = -10 if instance.value == 1 else 2
        Profile.objects.filter(user=obj.author).update(
            reputation=Greatest(F("reputation") + reputation_delta, 0)
        )


                                                                              
@receiver(post_save, sender=PostTag)
def tag_added_to_post(sender, instance, created, **kwargs):
                                                                
    if created:
        from apps.tags.models import Tag

        Tag.objects.filter(pk=instance.tag_id).update(
            usage_count=F("usage_count") + 1
        )


@receiver(post_delete, sender=PostTag)
def tag_removed_from_post(sender, instance, **kwargs):
                                                                    
    from apps.tags.models import Tag

    Tag.objects.filter(pk=instance.tag_id).update(
        usage_count=F("usage_count") - 1
    )
