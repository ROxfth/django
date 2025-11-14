from django.contrib.sitemaps import Sitemap

from .models import Article


class BlogSitemap(Sitemap):
    changefreq = 'never'
    priority = 0.5

    def items(self):
        return (
            Article.objects
            .filter(publish_at__isnull=False)
            .order_by('-publish_at')
        )

    def lastmod(self, obj: Article):
        return obj.publish_at
