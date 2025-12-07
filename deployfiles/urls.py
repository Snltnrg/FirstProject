from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import path, include
from teaCoffee.views import *
from teaCoffee.genericView import *
from teaCoffee.sitemaps import ProductSitemap

from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve
from django.views.generic.base import TemplateView

sitemaps = {
    'products': ProductSitemap,
}

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', baseData, name='home'),

    # каталог
    path('catalog/', ProductListView.as_view(), name='catalog'),
    path('catalog/<slug:slug>/', ProductDetailView.as_view(), name='productDetail'),

    # вход, выход, регистрация
    path('register', register, name='register'),
    path('login', login, name='login'),
    path('logout', logout, name='logout'),

    # персональные страницы пользователя
    path('cabinet', personalCabinet, name='personalCabinet'),
    path('Cabinet/cart', personalCart, name='personalCart'),
    path('cart/prepare-order/', cartPrepareOrder, name='cartPrepareOrder'),
    path('cabinet/orders/', orderList, name='orderList'),
    path('cabinet/orders/<int:orderid>/', orderDetail, name='orderDetail'),
    path('cabinet/profile', editProfile, name='editProfile'),

    # функционал смены пароля
    path('cabinet/password-change/', changePassword, name='changePassword'),

    # функционал сброса пароля
    path('password-reset/', passwordReset, name='passwordReset'),
    path('password-reset/done/', passwordResetDone, name='passwordResetDone'),
    path('password-reset/<uidb64>/<token>/', passwordResetConfirm, name='passwordResetConfirm'),
    path('password-reset/complete/', passwordResetComplete, name='passwordResetComplete'),

    # безстраничная работа
    path('cart/add/<int:variantid>/', addToCart, name='addToCart'),
    path('cart/reduce/<int:variantid>/', reduceCartItem, name='reduceCartItem'),
    path('cart/remove/<int:variantid>/', removeFromCart, name='removeFromCart'),
    path('cart/state/', getCartState, name='getCartState'),
    path('orders/create', createOrder, name='createOrder'),

    # иные страницы
    path('about', about, name='about'),

    # виджет погоды
    path('weather/data/', weatherData, name='weatherData'),

    # новостная лента
    path('news/', newsData, name='newsData'),

    # энциклопедия
    path('articles/', articleList, name='articleList'),
    path('articles/<slug:slugarticle>/', articleDetail, name='articleDetail'),
    
    # кастомная админская панель
    path('staff/', include('staffPanel.urls')),

    # Карта
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    path('media/<path:path>', serve, {'document_root': settings.MEDIA_ROOT}),
    path('robots.txt', TemplateView.as_view(
        template_name='robots.txt', 
        content_type='text/plain'
    )),
]

handler404 = 'teaCoffee.views.page_404'

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)