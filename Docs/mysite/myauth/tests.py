from django.test import TestCase
from django.urls import reverse


class GetCookieTestCase(TestCase):
    def test_get_cookie_view(self):
        response = self.client.get(reverse('accounts:cookie_get'))
        self.assertContains(response, 'Cookie value')


class FooBarViewTest(TestCase):
    def test_foo_bar_view(self):
        response = self.client.get(reverse('accounts:foo-bar'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['Content-Type'], 'application/json')
        expected_data = {'foo': 'bar', 'spam': 'eggs'}
        self.assertJSONEqual(response.content, expected_data)
