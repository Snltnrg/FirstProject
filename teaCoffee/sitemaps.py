from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from teaCoffee.models import Product
from django.utils import timezone

class ProductSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.9

    def items(self):
        return Product.objects.filter(
            productvariant__stockquantity__gt=0
        ).distinct()

    def lastmod(self, obj):
        return getattr(obj, 'updated', timezone.now())