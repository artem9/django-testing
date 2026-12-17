from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from notes.models import Note
from notes.forms import NoteForm

User = get_user_model()


class TestContent(TestCase):
    NOTES_COUNT = 20
    NOTES_LIST_URL = reverse('notes:list')

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username='Notes author')
        all_notes = [
            Note(
                title=f'User note {index}',
                text=f'Text of the {index} user\'s note',
                slug=f'test-{index}-note',
                author=cls.author
            )
            for index in range(1, cls.NOTES_COUNT + 1)
        ]
        cls.notes = Note.objects.bulk_create(all_notes)

    def setUp(self):
        self.client.force_login(self.author)

    def test_notes_count(self):
        response = self.client.get(self.NOTES_LIST_URL)
        object_list = response.context['object_list']
        notes_count = object_list.count()
        self.assertEqual(notes_count, self.NOTES_COUNT)

    def test_notes_order(self):
        response = self.client.get(self.NOTES_LIST_URL)
        object_list = response.context['object_list']
        all_ids = [obj.id for obj in object_list]
        sorted_ids = sorted(all_ids)
        self.assertEqual(all_ids, sorted_ids)

    def test_detail_note_view_has_form(self):
        test_note = self.notes[0]
        detail_url = reverse('notes:edit', kwargs={'slug': test_note.slug})
        response = self.client.get(detail_url)
        self.assertIn('form', response.context)
        self.assertIsInstance(response.context['form'], NoteForm)
