from http import HTTPStatus

import pytest
from pytest_django.asserts import assertRedirects, assertFormError

from django.urls import reverse

from news.models import Comment
from news.forms import BAD_WORDS, WARNING


@pytest.mark.django_db
def test_anonymous_user_cant_create_comment(client, form_data, detail_url):
    client.post(detail_url, data=form_data)
    comments_count = Comment.objects.count()
    assert comments_count == 0


def test_user_can_create_comment(
    reader_client, detail_url, news, reader, form_data
):
    response = reader_client.post(detail_url, data=form_data)
    assertRedirects(response, f'{detail_url}#comments')
    comments_count = Comment.objects.count()
    assert comments_count == 1
    comment = Comment.objects.get()
    assert comment.text == form_data['text']
    assert comment.author == reader
    assert comment.news == news


def test_user_cant_use_bad_words(reader_client, detail_url, form_data):
    form_data['text'] = f'Какой-то текст, {BAD_WORDS[0]}, еще текст'
    response = reader_client.post(detail_url, data=form_data)
    assertFormError(response.context['form'], 'text', errors=[WARNING])
    comments_count = Comment.objects.count()
    assert comments_count == 0


def test_author_can_delete_comment(author_client, comment_id_arg, detail_url):
    delete_url = reverse('news:delete', args=comment_id_arg)
    response = author_client.delete(delete_url)
    assertRedirects(response, f'{detail_url}#comments')
    comments_count = Comment.objects.count()
    assert comments_count == 0


def test_user_cant_delete_comment_of_another_user(
    reader_client,
    comment_id_arg
):
    delete_url = reverse('news:delete', args=comment_id_arg)
    response = reader_client.delete(delete_url)
    assert response.status_code == HTTPStatus.NOT_FOUND
    comments_count = Comment.objects.count()
    assert comments_count == 1


def test_author_can_edit_comment(author_client, detail_url, comment_id_arg):
    new_text = 'Обновлённый комментарий'
    edit_url = reverse('news:edit', args=comment_id_arg)
    response = author_client.post(edit_url, data={'text': new_text})
    assertRedirects(response, f'{detail_url}#comments')
    comment = Comment.objects.get()
    assert comment.text == new_text


def test_user_cant_edit_comment_of_another_user(
    reader_client, comment, comment_id_arg, form_data
):
    new_text = 'Обновлённый комментарий'
    edit_url = reverse('news:edit', args=comment_id_arg)
    response = reader_client.post(edit_url, data={'text': new_text})
    assert response.status_code == HTTPStatus.NOT_FOUND
    comment.refresh_from_db()
    assert comment.text == form_data['text']
