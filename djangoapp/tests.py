import json
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import Client, TestCase

from . import restapis

STRONG_PASSWORD = 'correct-horse-battery-9'


def post_json(client, url, data, **headers):
    return client.post(url, json.dumps(data), content_type='application/json', **headers)


class CsrfTests(TestCase):
    def setUp(self):
        User.objects.create_user('amy', password=STRONG_PASSWORD)
        self.client = Client(enforce_csrf_checks=True)

    def test_posts_without_a_token_are_rejected(self):
        for url in ['/login/', '/register/', '/add_review/', '/logout/']:
            self.assertEqual(post_json(self.client, url, {}).status_code, 403, url)

    def test_login_works_with_the_token_from_the_page(self):
        page = self.client.get('/login/')
        token = self.client.cookies['csrftoken'].value
        self.assertContains(page, "'X-CSRFToken': '")
        response = post_json(
            self.client, '/login/', {'userName': 'amy', 'password': STRONG_PASSWORD}, HTTP_X_CSRFTOKEN=token
        )
        self.assertEqual(response.json()['status'], 'Authenticated')


class AccountTests(TestCase):
    def register(self, password):
        return post_json(self.client, '/register/', {
            'userName': 'ben', 'password': password, 'firstName': 'Ben', 'lastName': 'Lee', 'email': 'ben@example.com',
        }).json()

    def test_weak_password_is_rejected(self):
        self.assertIn('error', self.register('12345'))
        self.assertFalse(User.objects.filter(username='ben').exists())

    def test_strong_password_is_accepted(self):
        self.assertEqual(self.register(STRONG_PASSWORD)['status'], 'Authenticated')

    def test_logout_by_link_is_not_allowed(self):
        self.assertEqual(self.client.get('/logout/').status_code, 405)


class ReviewTests(TestCase):
    def test_author_is_the_logged_in_user(self):
        self.client.force_login(User.objects.create_user('amy'))
        with patch('djangoapp.views.post_review') as post_review:
            post_json(self.client, '/add_review/', {'name': 'someone else', 'review': 'Great'})
        self.assertEqual(post_review.call_args.args[0]['name'], 'amy')

    def test_anonymous_users_cannot_post(self):
        with patch('djangoapp.views.post_review') as post_review:
            response = post_json(self.client, '/add_review/', {'review': 'Great'})
        self.assertEqual(response.json()['status'], 403)
        post_review.assert_not_called()

    def test_review_text_cannot_change_the_service_url(self):
        with patch('djangoapp.restapis.requests.get') as get:
            restapis.analyze_review_sentiments('../admin?x=1#y')
        self.assertTrue(get.call_args.args[0].endswith('/analyze/..%2Fadmin%3Fx%3D1%23y'))
        self.assertIsNotNone(get.call_args.kwargs['timeout'])
