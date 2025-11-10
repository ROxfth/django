from django.views.generic import ListView

from .models import Article


class ArticlesListView(ListView):
    """Отображение списка статей."""
    model = Article
    template_name: str = 'blogapp/article_list.html'
    queryset = (
        Article.objects
        .select_related('author', 'category')
        .prefetch_related('tags')
        .defer('content')
    )

    def get_queryset(self):
        """Возвращает набор данных для отображения в шаблоне."""
        return self.queryset
