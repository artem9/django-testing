from http import HTTPStatus

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from notes.models import Note

User = get_user_model()


class TestRoutes(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username='Author')
        cls.reader = User.objects.create(username='Reader')
        cls.notes = Note.objects.create(
            author=cls.author,
            title='Test note',
            text='Test note text',
            slug='tst-nt'
        )

    def test_user_pages_availability(self):
        logged_in = False
        urls = (
            # for anonymous users
            ('notes:home', False),
            ('users:login', False),
            ('users:signup', False),
            # for logged in users
            ('notes:list', True),
            ('notes:add', True),
            ('notes:success', True),
            # see https://forum.djangoproject.com/t/showing-method-not-
            # allowed-get-users-logout/26044
            # ('users:logout', True),
        )

        for name, auth in urls:
            if auth and not logged_in:
                self.client.force_login(self.reader)
                logged_in = True
            with self.subTest(name=name):
                url = reverse(name)
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_note_detail_view_availability(self):
        users_statuses = (
            (self.author, HTTPStatus.OK),
            (self.reader, HTTPStatus.NOT_FOUND),
        )

        for user, status in users_statuses:
            self.client.force_login(user)
            with self.subTest(user=user, name='notes:detail'):
                url = reverse('notes:detail', kwargs={'slug': self.notes.slug})
                response = self.client.get(url)
                self.assertEqual(response.status_code, status)

    def test_availability_for_note_edit_and_delete(self):
        users_statuses = (
            (self.author, HTTPStatus.OK),
            (self.reader, HTTPStatus.NOT_FOUND),
        )

        for user, status in users_statuses:
            self.client.force_login(user)
            for name in ('notes:edit', 'notes:delete'):
                with self.subTest(user=user, name=name):
                    url = reverse(name, kwargs={'slug': self.notes.slug})
                    response = self.client.get(url)
                    self.assertEqual(response.status_code, status)

    def test_redirect_for_anonymous_users(self):
        login_url = reverse('users:login')
        urls = (
            ('notes:add', None),
            ('notes:success', None),
            ('notes:list', None),
            ('notes:detail', {'slug': self.notes.slug}),
            ('notes:edit', {'slug': self.notes.slug}),
            ('notes:delete', {'slug': self.notes.slug})
        )
        for name, kwargs in urls:
            with self.subTest(name=name):
                url = reverse(name, kwargs=kwargs)
                redirect_url = f'{login_url}?next={url}'
                response = self.client.get(url)
                self.assertRedirects(response, redirect_url)
