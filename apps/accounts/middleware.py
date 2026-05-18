   

from django.utils import timezone


class LastActivityMiddleware:
                                                                                  

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if request.user.is_authenticated:
                                                                             
            last_update = request.session.get("_last_activity_update")
            now = timezone.now()

            if last_update is None or (now - timezone.datetime.fromisoformat(last_update)).seconds > 300:
                request.user.profile.last_activity = now
                request.user.profile.save(update_fields=["last_activity"])
                request.session["_last_activity_update"] = now.isoformat()

        return response
