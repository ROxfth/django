from django.contrib.syndication.views import Feed
from django.views.generic import ListView, DetailView
from django.urls import reverse, reverse_lazy

from .models import Article


class ArticlesListView(ListView):
    """Отображение списка статей."""
    queryset = (
        Article.objects
        .filter(publish_at__isnull=False)
        .order_by('-publish_at')
    )

    def get_queryset(self):
        """Возвращает набор данных для отображения в шаблоне."""
        return self.queryset


class ArticleDetailView(DetailView):
    model = Article


class LatestArticlesFeed(Feed):
    title = 'Blog articles (latest)'
    description = 'Updates on changes and addition blog articles'
    link = reverse_lazy('blogapp:articles')

    def items(self):
        return (
            Article.objects
            .filter(publish_at__isnull=False)
            .order_by('-publish_at')[:5]
        )

    def item_title(self, item: Article) -> str:
        return item.title

    def item_description(self, item: Article) -> str:
        return item.body[:200]

    # def item_link(self, item: Article) -> str:
    #     return reverse('blogapp:article', kwargs={'pk': item.pk})
