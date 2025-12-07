from django.urls import path
from django.contrib.auth.decorators import user_passes_test
from . import views

staff_required = user_passes_test(lambda u: u.is_staff or u.is_superuser)

urlpatterns = [
    # Работа с товарами
    path('products/', staff_required(views.StaffProductList.as_view()), name='staff_products'),
    path('products/add/', staff_required(views.StaffProductCreate.as_view()), name='staff_product_add'),
    path('products/<slug:slug>/', staff_required(views.StaffProductDetail.as_view()), name='staff_product_detail'),
    path('products/<slug:slug>/edit/', staff_required(views.StaffProductUpdate.as_view()), name='staff_product_edit'),
    path('products/<slug:slug>/delete/', staff_required(views.StaffProductDelete.as_view()), name='staff_product_delete'),
    
    # Работа с вариантами
    path('products/<slug:slug>/variants/', staff_required(views.StaffProductVariants.as_view()), name='staff_product_variants'),
    path('variants/add/<int:product_id>/', staff_required(views.StaffVariantCreate.as_view()), name='staff_variant_add'),
    path('variants/<int:pk>/edit/', staff_required(views.StaffVariantUpdate.as_view()), name='staff_variant_edit'),
    path('variants/<int:pk>/delete/', staff_required(views.StaffVariantDelete.as_view()), name='staff_variant_delete'),

    # Работа с заказами
    path('orders/', staff_required(views.StaffOrderList.as_view()), name='staff_orders'),
    path('orders/<int:pk>/', staff_required(views.StaffOrderDetail.as_view()), name='staff_order_detail'),
    path('orders/<int:pk>/edit/', staff_required(views.StaffOrderUpdate.as_view()), name='staff_order_edit'),
    path('orders/<int:pk>/delete/', staff_required(views.StaffOrderDelete.as_view()), name='staff_order_delete'),

    # работа со статьями
    path('articles/', staff_required(views.StaffArticleList.as_view()), name='staff_articles'),
    path('articles/add/', staff_required(views.StaffArticleCreate.as_view()), name='staff_article_add'),
    path('articles/<slug:slug>/', staff_required(views.StaffArticleDetail.as_view()), name='staff_article_detail'),
    path('articles/<slug:slug>/edit/', staff_required(views.StaffArticleUpdate.as_view()), name='staff_article_edit'),
    path('articles/<slug:slug>/delete/', staff_required(views.StaffArticleDelete.as_view()), name='staff_article_delete'),
    
    # Статистика
    path('statistics/', staff_required(views.StaffStatistics.as_view()), name='staff_statistics'),
    path('top-products/', staff_required(views.TopProductsView.as_view()), name='staff_top_products'),
]