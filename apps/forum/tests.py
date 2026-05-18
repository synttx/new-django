   

from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType
from django.db import IntegrityError
from django.test import TestCase, TransactionTestCase
from django.urls import reverse

from apps.accounts.models import Profile
from apps.forum.models import Answer, Bookmark, Comment, Post, PostTag, Vote
from apps.tags.models import Category, Tag, TagSynonym


                                                                                 
             
                                                                                 


class ProfileSignalTest(TestCase):
                                                           

    def test_profile_created_on_user_creation(self):
        user = User.objects.create_user("tester", "t@test.com", "pass123")
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertEqual(user.profile.reputation, 0)

    def test_profile_rank_display(self):
        user = User.objects.create_user("ranker", "r@test.com", "pass123")
        user.profile.reputation = 5000
        user.profile.save()
        self.assertEqual(user.profile.rank, "gold")
        self.assertEqual(user.profile.rank_display, "⭐ Gold")


class PostModelTest(TestCase):
                                                                               

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("author", "a@test.com", "pass123")
        cls.cat = Category.objects.create(name="Python", slug="python")

    def test_slug_auto_generation(self):
        post = Post.objects.create(
            title="How to use Django ORM?",
            body="Some body text",
            author=self.user,
            category=self.cat,
        )
        self.assertEqual(post.slug, "how-to-use-django-orm")

    def test_body_html_rendering(self):
        post = Post.objects.create(
            title="Markdown test",
            body="**bold** and `code`",
            author=self.user,
        )
        self.assertIn("<strong>bold</strong>", post.body_html)
        self.assertIn("<code>code</code>", post.body_html)

    def test_view_count_increment_atomic(self):
                                                 
        post = Post.objects.create(
            title="View test", body=".", author=self.user,
        )
        initial = post.view_count
        post.increment_views()
        post.refresh_from_db()
        self.assertEqual(post.view_count, initial + 1)

    def test_get_absolute_url(self):
        post = Post.objects.create(
            title="URL test", body=".", author=self.user,
        )
        expected = f"/post/{post.pk}-url-test/"
        self.assertEqual(post.get_absolute_url(), expected)


class AnswerSignalTest(TestCase):
                                                         

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("answerer", "ans@test.com", "pass123")
        cls.post = Post.objects.create(
            title="Signal test", body=".", author=cls.user,
        )

    def test_answer_count_increments(self):
        self.assertEqual(self.post.answer_count, 0)
        Answer.objects.create(post=self.post, author=self.user, body="Answer 1")
        self.post.refresh_from_db()
        self.assertEqual(self.post.answer_count, 1)

    def test_answer_count_decrements(self):
        answer = Answer.objects.create(
            post=self.post, author=self.user, body="Temp answer",
        )
        self.post.refresh_from_db()
        self.assertEqual(self.post.answer_count, 1)
        answer.delete()
        self.post.refresh_from_db()
        self.assertEqual(self.post.answer_count, 0)


class VoteModelTest(TransactionTestCase):
                                                                           

    def setUp(self):
        self.user = User.objects.create_user("voter", "v@test.com", "pass123")
        self.other = User.objects.create_user("other", "o@test.com", "pass123")
        self.post = Post.objects.create(
            title="Vote test", body=".", author=self.other,
        )
        self.post_ct = ContentType.objects.get_for_model(Post)

    def test_upvote_increments_score(self):
        Vote.objects.create(
            user=self.user, content_type=self.post_ct,
            object_id=self.post.pk, value=1,
        )
        self.post.refresh_from_db()
        self.assertEqual(self.post.vote_score, 1)

    def test_downvote_decrements_score(self):
        Vote.objects.create(
            user=self.user, content_type=self.post_ct,
            object_id=self.post.pk, value=-1,
        )
        self.post.refresh_from_db()
        self.assertEqual(self.post.vote_score, -1)

    def test_unique_vote_constraint(self):
                                                             
        Vote.objects.create(
            user=self.user, content_type=self.post_ct,
            object_id=self.post.pk, value=1,
        )
        with self.assertRaises(IntegrityError):
            Vote.objects.create(
                user=self.user, content_type=self.post_ct,
                object_id=self.post.pk, value=-1,
            )

    def test_vote_value_check_constraint(self):
                                                     
        with self.assertRaises(IntegrityError):
            Vote.objects.create(
                user=self.user, content_type=self.post_ct,
                object_id=self.post.pk, value=5,
            )

    def test_reputation_change_on_upvote(self):
                                                                   
        initial_rep = self.other.profile.reputation
        Vote.objects.create(
            user=self.user, content_type=self.post_ct,
            object_id=self.post.pk, value=1,
        )
        self.other.profile.refresh_from_db()
        self.assertGreater(self.other.profile.reputation, initial_rep)


class CommentModelTest(TestCase):
                                                                  

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("commenter", "c@test.com", "pass123")
        cls.post = Post.objects.create(
            title="Comment test", body=".", author=cls.user,
        )

    def test_comment_on_post(self):
        ct = ContentType.objects.get_for_model(Post)
        Comment.objects.create(
            content_type=ct, object_id=self.post.pk,
            author=self.user, body="Nice question!",
        )
        self.assertEqual(self.post.comments.count(), 1)

    def test_comment_on_answer(self):
        answer = Answer.objects.create(
            post=self.post, author=self.user, body="My answer",
        )
        ct = ContentType.objects.get_for_model(Answer)
        Comment.objects.create(
            content_type=ct, object_id=answer.pk,
            author=self.user, body="Thanks!",
        )
        self.assertEqual(answer.comments.count(), 1)


class TagModelTest(TestCase):
                                                     

    def test_tag_slug_generation(self):
        user = User.objects.create_user("tagger", "tag@test.com", "pass123")
        tag = Tag.objects.create(name="Django REST", slug="django-rest", created_by=user)
        self.assertEqual(tag.slug, "django-rest")

    def test_tag_synonym(self):
        user = User.objects.create_user("syn", "syn@test.com", "pass123")
        tag_main = Tag.objects.create(name="python", slug="python", created_by=user)
        tag_alias = Tag.objects.create(name="py", slug="py", created_by=user)
        synonym = TagSynonym.objects.create(source_tag=tag_alias, target_tag=tag_main)
        self.assertEqual(synonym.target_tag, tag_main)


class CategoryModelTest(TestCase):
                                                          

    def test_full_path(self):
        parent = Category.objects.create(name="Programming", slug="prog")
        child = Category.objects.create(
            name="Web", slug="web", parent=parent,
        )
        self.assertEqual(child.full_path, "Programming \u203a Web")

    def test_root_category_path(self):
        root = Category.objects.create(name="DevOps", slug="devops")
        self.assertEqual(root.full_path, "DevOps")


                                                                                 
            
                                                                                 


class PostListViewTest(TestCase):
                                                                   

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("viewer", "v@test.com", "pass123")
        cls.cat = Category.objects.create(name="Test", slug="test")
        cls.tag = Tag.objects.create(name="django", slug="django", created_by=cls.user)
        cls.post = Post.objects.create(
            title="Test Post Title",
            body="Body text for search",
            author=cls.user,
            category=cls.cat,
            status=Post.Status.PUBLISHED,
        )
        PostTag.objects.create(post=cls.post, tag=cls.tag)

    def test_list_view_200(self):
        response = self.client.get(reverse("forum:post_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Post Title")

    def test_search_filter(self):
        response = self.client.get(reverse("forum:post_list"), {"q": "search"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Post Title")

    def test_search_no_results(self):
        response = self.client.get(reverse("forum:post_list"), {"q": "nonexistent"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No questions found")

    def test_tag_filter(self):
        response = self.client.get(reverse("forum:post_list"), {"tag": "django"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Post Title")

    def test_sort_by_votes(self):
        response = self.client.get(reverse("forum:post_list"), {"sort": "votes"})
        self.assertEqual(response.status_code, 200)


class PostDetailViewTest(TestCase):
                                           

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("detail", "d@test.com", "pass123")
        cls.post = Post.objects.create(
            title="Detail Test",
            body="**Bold body**",
            author=cls.user,
            status=Post.Status.PUBLISHED,
        )

    def test_detail_view_200(self):
        response = self.client.get(self.post.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Detail Test")

    def test_view_count_incremented(self):
        initial = self.post.view_count
        self.client.get(self.post.get_absolute_url())
        self.post.refresh_from_db()
        self.assertEqual(self.post.view_count, initial + 1)

    def test_markdown_rendered(self):
        response = self.client.get(self.post.get_absolute_url())
        self.assertContains(response, "<strong>Bold body</strong>")


class PostCreateViewTest(TestCase):
                                                        

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("creator", "cr@test.com", "pass123")

    def test_anonymous_redirect(self):
        response = self.client.get(reverse("forum:post_create"))
        self.assertEqual(response.status_code, 302)

    def test_authenticated_access(self):
        self.client.login(username="creator", password="pass123")
        response = self.client.get(reverse("forum:post_create"))
        self.assertEqual(response.status_code, 200)

    def test_post_creation(self):
        self.client.login(username="creator", password="pass123")
        response = self.client.post(
            reverse("forum:post_create"),
            {"title": "New Question", "body": "Question body here with enough length", "tag_names": "python, django", "status": "published"},
        )
                                                  
        if response.status_code == 200:
                                                      
            pass
        else:
            self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(title="New Question").exists())


class VoteViewTest(TestCase):
                                

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("voteuser", "vu@test.com", "pass123")
        cls.other = User.objects.create_user("postowner", "po@test.com", "pass123")
        cls.post = Post.objects.create(
            title="Vote Target", body=".", author=cls.other,
        )

    def test_anonymous_vote_redirect(self):
        ct_id = ContentType.objects.get_for_model(Post).pk
        response = self.client.get(
            reverse("forum:vote", args=[ct_id, self.post.pk, 1]),
        )
        self.assertEqual(response.status_code, 302)

    def test_authenticated_vote(self):
        self.client.login(username="voteuser", password="pass123")
        ct_id = ContentType.objects.get_for_model(Post).pk
        response = self.client.get(
            reverse("forum:vote", args=[ct_id, self.post.pk, 1]),
        )
        self.assertEqual(response.status_code, 302)
        self.post.refresh_from_db()
        self.assertEqual(self.post.vote_score, 1)


class BookmarkViewTest(TestCase):
                                

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("bookmarker", "bm@test.com", "pass123")
        cls.post = Post.objects.create(
            title="Bookmark Me", body=".", author=cls.user,
        )

    def test_toggle_bookmark_on(self):
        self.client.login(username="bookmarker", password="pass123")
        response = self.client.post(
            reverse("forum:toggle_bookmark", args=[self.post.pk]),
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Bookmark.objects.filter(user=self.user, post=self.post).exists())

    def test_toggle_bookmark_off(self):
        self.client.login(username="bookmarker", password="pass123")
        Bookmark.objects.create(user=self.user, post=self.post)
        self.client.post(
            reverse("forum:toggle_bookmark", args=[self.post.pk]),
        )
        self.assertFalse(Bookmark.objects.filter(user=self.user, post=self.post).exists())


                                                                                 
                         
                                                                                 


class CategoryViewTest(TestCase):
                                               

    @classmethod
    def setUpTestData(cls):
        cls.cat = Category.objects.create(
            name="Web Dev", slug="web-dev", description="Web development",
        )

    def test_category_list_200(self):
        response = self.client.get(reverse("tags:category_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Web Dev")

    def test_category_detail_200(self):
        response = self.client.get(
            reverse("tags:category_detail", args=["web-dev"]),
        )
        self.assertEqual(response.status_code, 200)


class TagViewTest(TestCase):
                                          

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("tagview", "tv@test.com", "pass123")
        cls.tag = Tag.objects.create(name="python", slug="python", created_by=cls.user)

    def test_tag_list_200(self):
        response = self.client.get(reverse("tags:tag_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "python")

    def test_tag_detail_200(self):
        response = self.client.get(reverse("tags:tag_detail", args=["python"]))
        self.assertEqual(response.status_code, 200)


                                                                                 
                    
                                                                                 


class AccountViewTest(TestCase):
                                                   

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("acctuser", "au@test.com", "pass123")

    def test_login_page_200(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)

    def test_register_page_200(self):
        response = self.client.get(reverse("accounts:register"))
        self.assertEqual(response.status_code, 200)

    def test_login_success(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "acctuser", "password": "pass123"},
        )
        self.assertEqual(response.status_code, 302)

    def test_profile_page_200(self):
        response = self.client.get(
            reverse("accounts:profile", args=["acctuser"]),
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "acctuser")

    def test_register_new_user(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newguy",
                "email": "newguy@test.com",
                "password1": "testP@ss42Xz",
                "password2": "testP@ss42Xz",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newguy").exists())
