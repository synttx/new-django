   

from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand

from apps.forum.models import Answer, Comment, Post, PostTag, Vote
from apps.tags.models import Category, Tag


class Command(BaseCommand):
    help = "Seed the database with sample forum data"

    def handle(self, *args, **options):
        self.stdout.write("Seeding database...")

                                                                           
        users = []
        for name in ["alice", "bob", "charlie", "diana", "eve"]:
            user, created = User.objects.get_or_create(
                username=name,
                defaults={"email": f"{name}@example.com", "is_active": True},
            )
            if created:
                user.set_password("testpass123")
                user.save()
            users.append(user)

        admin_user, created = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@example.com", "is_staff": True, "is_superuser": True},
        )
        if created:
            admin_user.set_password("admin")
            admin_user.save()

                                                                           
        prog, _ = Category.objects.get_or_create(name="Programming", defaults={"slug": "programming", "description": "General programming topics"})
        web, _ = Category.objects.get_or_create(name="Web Development", defaults={"slug": "web-development", "parent": prog, "description": "Frontend & backend web dev"})
        data, _ = Category.objects.get_or_create(name="Databases", defaults={"slug": "databases", "parent": prog, "description": "SQL, NoSQL, ORM"})
        devops, _ = Category.objects.get_or_create(name="DevOps", defaults={"slug": "devops", "description": "CI/CD, Docker, Kubernetes"})

                                                                           
        tag_names = ["python", "django", "javascript", "sql", "postgresql", "docker", "rest-api", "html", "css", "git"]
        tags = {}
        for name in tag_names:
            tag, _ = Tag.objects.get_or_create(name=name, defaults={"slug": name, "created_by": users[0]})
            tags[name] = tag

                                                                           
        posts_data = [
            ("How to use Django ORM select_related?", "I'm seeing N+1 queries in my Django app. How do I use `select_related` and `prefetch_related` to optimize?", web, ["django", "python", "sql"], users[0]),
            ("What is the difference between REST and GraphQL?", "I'm building an API and not sure which approach to choose. What are the **pros and cons** of each?", web, ["rest-api", "javascript"], users[1]),
            ("Docker compose for Django + PostgreSQL", "Looking for a solid `docker-compose.yml` setup for Django with PostgreSQL. Any best practices?", devops, ["docker", "django", "postgresql"], users[2]),
            ("Best practices for database indexing?", "My queries are slow. What columns should I index and when should I use composite indexes?", data, ["sql", "postgresql"], users[3]),
            ("How to implement user authentication in Django?", "I need login, registration, and password reset. Should I use Django's built-in auth or a third-party package?", web, ["django", "python"], users[4]),
        ]

        for title, body, category, tag_list, author in posts_data:
            post, created = Post.objects.get_or_create(
                title=title,
                defaults={
                    "body": body,
                    "author": author,
                    "category": category,
                    "status": Post.Status.PUBLISHED,
                },
            )
            if created:
                for tag_name in tag_list:
                    PostTag.objects.get_or_create(post=post, tag=tags[tag_name])

                             
                Answer.objects.get_or_create(
                    post=post,
                    author=users[(users.index(author) + 1) % len(users)],
                    defaults={"body": f"Great question! Here's my take on **{title.lower()}**...\n\nYou should consider using the official documentation as a starting point."},
                )

                              
                post_ct = ContentType.objects.get_for_model(Post)
                Comment.objects.get_or_create(
                    content_type=post_ct,
                    object_id=post.pk,
                    author=users[(users.index(author) + 2) % len(users)],
                    defaults={"body": "Can you provide more details about your use case?"},
                )

                           
                Vote.objects.get_or_create(
                    user=users[(users.index(author) + 1) % len(users)],
                    content_type=post_ct,
                    object_id=post.pk,
                    defaults={"value": 1},
                )

        self.stdout.write(self.style.SUCCESS(
            f"Done! Created {User.objects.count()} users, "
            f"{Category.objects.count()} categories, "
            f"{Tag.objects.count()} tags, "
            f"{Post.objects.count()} posts, "
            f"{Answer.objects.count()} answers."
        ))
        self.stdout.write(self.style.SUCCESS("Admin login: admin / admin"))
