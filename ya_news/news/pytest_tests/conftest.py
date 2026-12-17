from datetime import datetime, timedelta

import pytest

from django.conf import settings
from django.test.client import Client
from django.utils import timezone
from django.urls import reverse

from news.models import Comment, News


@pytest.fixture
def author(django_user_model):
    return django_user_model.objects.create(username='author')


@pytest.fixture
def reader(django_user_model):
    return django_user_model.objects.create(username='reader')


@pytest.fixture
def author_client(author):
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def reader_client(reader):
    client = Client()
    client.force_login(reader)
    return client


@pytest.fixture
def news():
    news = News.objects.create(
        title='Title',
        text='Text'
    )
    return news


@pytest.fixture
def news_id_arg(news):
    return (news.id,)


@pytest.fixture
def form_data():
    return {
        'text': 'Comment text'
    }


@pytest.fixture
def comment(news, author, form_data):
    cmmt = Comment.objects.create(
        news=news,
        author=author,
        text=form_data['text']
    )
    return cmmt


@pytest.fixture
def comment_id_arg(comment):
    return (comment.id,)


@pytest.fixture
def bulk_news():
    today = datetime.today()
    all_news = [
        News(
            title=f'Новость {index}',
            text='Просто текст.',
            date=today - timedelta(days=index)
        )
        for index in range(settings.NEWS_COUNT_ON_HOME_PAGE + 1)
    ]
    News.objects.bulk_create(all_news)


@pytest.fixture
def bulk_comments(news, author):
    now = timezone.now()
    for index in range(10):
        comment = Comment.objects.create(
            news=news, author=author, text=f'Tекст {index}'
        )
        comment.created = now + timedelta(days=index)
        comment.save()


@pytest.fixture
def detail_url(news_id_arg):
    return reverse('news:detail', args=news_id_arg)
