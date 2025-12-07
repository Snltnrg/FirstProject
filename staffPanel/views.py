from .forms import *
from datetime import timedelta
from django.contrib import messages
from django.db.models import Count, Sum, Q, F
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from taggit.models import Tag
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from teaCoffee.models import Product, Productvariant, Category, Manufacturerscountries, Orderitems, Orders, Paymentsmethods, Shippingmethods, Article
from django.db import transaction

class StaffProductList(ListView):
    model = Product
    template_name = 'staffPanel/product_list.html'
    context_object_name = 'products'
    paginate_by = 50
    
    def get_queryset(self):
        queryset = Product.objects.select_related('categoryid', 'countryid').prefetch_related('tags')
        
        category = self.request.GET.get('category')
        country = self.request.GET.get('country')
        tag = self.request.GET.get('tag')
        search = self.request.GET.get('search')
        sort = self.request.GET.get('sort', 'id')
        order = self.request.GET.get('order', 'desc')
        
        if category:
            queryset = queryset.filter(categoryid__slugcategory=category)
        if country:
            queryset = queryset.filter(countryid__country=country)
        if tag:
            queryset = queryset.filter(tags__name=tag)
        if search:
            queryset = queryset.filter(
                Q(id__icontains=search) |
                Q(productname__icontains=search) | 
                Q(brand__icontains=search) |
                Q(slugproduct__icontains=search) |
                Q(productvariant__sku__icontains=search)
            ).distinct()
        
        if sort == 'id':
            if order == 'asc':
                queryset = queryset.order_by('id')
            else:
                queryset = queryset.order_by('-id')
        elif sort == 'name':
            if order == 'asc':
                queryset = queryset.order_by('productname')
            else:
                queryset = queryset.order_by('-productname')
        elif sort == 'brand':
            if order == 'asc':
                queryset = queryset.order_by('brand')
            else:
                queryset = queryset.order_by('-brand')
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['countries'] = Manufacturerscountries.objects.all()
        context['tags'] = Tag.objects.filter(product__isnull=False).distinct().order_by('name')
        return context


class StaffProductDetail(DetailView):
    model = Product
    template_name = 'staffPanel/product_detail.html'
    context_object_name = 'product'
    slug_field = 'slugproduct'
    slug_url_kwarg = 'slug'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['variants'] = self.object.productvariant_set.all()
        return context
    
class StaffProductCreate(CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'staffPanel/product_form.html'
    success_url = reverse_lazy('staff_products')
    
    def form_valid(self, form):
        messages.success(self.request, "✅ Товар успешно создан")
        return super().form_valid(form)

class StaffProductUpdate(UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'staffPanel/product_form.html'
    slug_field = 'slugproduct'
    slug_url_kwarg = 'slug'
    
    def form_valid(self, form):
        messages.success(self.request, "✅ Товар успешно обновлен")
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('staff_product_detail', kwargs={'slug': self.object.slugproduct})

class StaffProductDelete(DeleteView):
    model = Product
    template_name = 'staffPanel/confirm_delete.html'
    success_url = reverse_lazy('staff_products')
    slug_field = 'slugproduct'
    slug_url_kwarg = 'slug'
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, "✅ Товар успешно удален")
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_name'] = f"товар '{self.object.productname}'"
        return context

class StaffProductVariants(ListView):
    model = Productvariant
    template_name = 'staffPanel/variant_list.html'
    context_object_name = 'variants'
    
    def get_queryset(self):
        self.product = get_object_or_404(Product, slugproduct=self.kwargs['slug'])
        return Productvariant.objects.filter(productid=self.product).order_by('weight')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['product'] = self.product
        return context

class StaffVariantCreate(CreateView):
    model = Productvariant
    form_class = ProductVariantForm
    template_name = 'staffPanel/variant_form.html'
    
    def form_valid(self, form):
        # привязка к родительскому товару
        product = get_object_or_404(Product, id=self.kwargs['product_id'])
        form.instance.productid = product
        messages.success(self.request, "✅ Вариант товара успешно создан")
        return super().form_valid(form)
    
    def get_success_url(self):
        product = get_object_or_404(Product, id=self.kwargs['product_id'])
        return reverse_lazy('staff_product_variants', kwargs={'slug': product.slugproduct})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['product'] = get_object_or_404(Product, id=self.kwargs['product_id'])
        return context

class StaffVariantUpdate(UpdateView):
    model = Productvariant
    form_class = ProductVariantForm
    template_name = 'staffPanel/variant_form.html'
    
    def form_valid(self, form):
        messages.success(self.request, "✅ Вариант товара успешно обновлен")
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('staff_product_variants', kwargs={'slug': self.object.productid.slugproduct})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['product'] = self.object.productid
        return context

class StaffVariantDelete(DeleteView):
    model = Productvariant
    template_name = 'staffPanel/confirm_delete.html'
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, "✅ Вариант товара успешно удален")
        return super().delete(request, *args, **kwargs)
    
    def get_success_url(self):
        return reverse_lazy('staff_product_variants', kwargs={'slug': self.object.productid.slugproduct})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_name'] = f"вариант {self.object.weight}г товара '{self.object.productid.productname}'"
        return context
    
class StaffOrderList(ListView):
    model = Orders
    template_name = 'staffPanel/order_list.html'
    context_object_name = 'orders'
    paginate_by = 50
    
    def get_queryset(self):
        queryset = Orders.objects.select_related(
            'userid', 
            'userid__userid',
            'paymentmethodid',
            'shippingmethodid',
            'addressid'
        ).order_by('-orderdate')
        
        status = self.request.GET.get('status')
        payment_status = self.request.GET.get('payment_status')
        payment_method = self.request.GET.get('payment_method')
        shipping_method = self.request.GET.get('shipping_method')
        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')
        search = self.request.GET.get('search')
        
        exclude_completed = self.request.GET.get('exclude_completed')
        
        if status:
            queryset = queryset.filter(orderstatus=status)
        
        if payment_status:
            if payment_status == 'true':
                queryset = queryset.filter(paymentstatus=True)
            elif payment_status == 'false':
                queryset = queryset.filter(paymentstatus=False)
        
        if payment_method:
            queryset = queryset.filter(paymentmethodid=payment_method)
        if shipping_method:
            queryset = queryset.filter(shippingmethodid=shipping_method)
        if date_from:
            queryset = queryset.filter(orderdate__gte=date_from)
        if date_to:
            queryset = queryset.filter(orderdate__lte=date_to)
        if exclude_completed:
            queryset = queryset.exclude(orderstatus=Orders.Status.COMPLETED)

        if search:
            search = search.strip()
            
            # Если поиск по номеру заказа (только цифры)
            if search.isdigit():
                queryset = queryset.filter(id=search)
            # Если поиск по телефону (начинается с +)
            elif search.startswith('+'):
                queryset = queryset.filter(userid__phone__icontains=search)
            else:
                queryset = queryset.filter(
                    Q(userid__userid__username__icontains=search) |
                    Q(userid__userid__first_name__icontains=search) |
                    Q(userid__userid__last_name__icontains=search)
                )
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['payment_methods'] = Paymentsmethods.objects.all()
        context['shipping_methods'] = Shippingmethods.objects.all()
        context['status_choices'] = Orders.Status.choices
        return context


class StaffOrderDetail(DetailView):
    model = Orders
    template_name = 'staffPanel/order_detail.html'
    context_object_name = 'order'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['order_items'] = Orderitems.objects.filter(
            orderid=self.object
        ).select_related('productvariantid__productid')
        return context


class StaffOrderUpdate(UpdateView):
    model = Orders
    template_name = 'staffPanel/order_form.html'
    fields = ['orderstatus', 'paymentstatus', 'paymentmethodid', 'shippingmethodid', 'addressid', 'textaddress']
    
    # установка даты при выполненных заказах
    def form_valid(self, form):
        if form.cleaned_data['orderstatus'] == Orders.Status.COMPLETED and not self.object.completiondate:
            form.instance.completiondate = timezone.now()
        elif form.cleaned_data['orderstatus'] != Orders.Status.COMPLETED and self.object.completiondate:
            form.instance.completiondate = None
            
        messages.success(self.request, "✅ Заказ успешно обновлен")
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('staff_order_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = Orders.Status.choices
        context['payment_methods'] = Paymentsmethods.objects.all()
        context['shipping_methods'] = Shippingmethods.objects.all()
        return context


class StaffOrderDelete(DeleteView):
    model = Orders
    template_name = 'staffPanel/confirm_delete.html'
    success_url = reverse_lazy('staff_orders')
    
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        order = self.get_object()

        if order.orderstatus != Orders.Status.NEW or order.paymentstatus:
            messages.error(request, "❌ Можно удалять только новые неоплаченные заказы")
            return redirect('staff_orders')
        
        # Возврат на склад количества товаров из заказа
        order_items = Orderitems.objects.filter(orderid=order)
        for item in order_items:
            variant = item.productvariantid
            variant.stockquantity += item.quantity
            variant.save(update_fields=['stockquantity'])
        
        # Удаление из базы вариантов
        order_items.delete()
        
        # Удаляем сам заказ
        order.delete()
        
        messages.success(request, "✅ Заказ успешно удален. Товары возвращены на склад.")
        return redirect(self.success_url)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_name'] = f"заказ №{self.object.id}"
        return context  

class StaffStatistics(TemplateView):
    template_name = 'staffPanel/statistics.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Общая статистика
        total_products = Product.objects.count()
        total_variants = Productvariant.objects.count()
        low_stock = Productvariant.objects.filter(stockquantity__lt=10).count()
        out_of_stock = Productvariant.objects.filter(stockquantity=0).count()
        
        # Статистика по категориям
        categories_stats = Category.objects.annotate(
            product_count=Count('product'),
            variant_count=Count('product__productvariant')
        )
        
        context.update({
            'total_products': total_products,
            'total_variants': total_variants,
            'low_stock': low_stock,
            'out_of_stock': out_of_stock,
            'categories_stats': categories_stats,
        })
        
        return context

class TopProductsView(ListView):
    # топ товаров, высчитывает самые популярные товары исходя из купленного количества в завершённых заказах за выбираемые периоды (всё время, месяц, неделя, настраиваемый)
    template_name = 'staffPanel/top_products.html'
    context_object_name = 'top_products'
    
    # полученин параметров текущих параметров
    def get_queryset(self):
        period = self.request.GET.get('period', 'all_time')
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        
        completed_orders = Orders.objects.filter(orderstatus=Orders.Status.COMPLETED)
        # фильтрация если выбрано
        if period == 'week':
            start_date = timezone.now() - timedelta(days=7)
            completed_orders = completed_orders.filter(orderdate__gte=start_date)
        elif period == 'month':
            start_date = timezone.now() - timedelta(days=30)
            completed_orders = completed_orders.filter(orderdate__gte=start_date)
        elif period == 'arbitrary':
            if start_date:
                completed_orders = completed_orders.filter(orderdate__date__gte=start_date)
            if end_date:
                completed_orders = completed_orders.filter(orderdate__date__lte=end_date)

        # вывод 10 первых товаров по проданному количеству
        top_products = Orderitems.objects.filter(
            orderid__in=completed_orders
        ).select_related('productvariantid__productid').values(
            'productvariantid__productid__id',
            'productvariantid__productid__productname',
            'productvariantid__productid__brand',
            'productvariantid__productid__slugproduct'
        ).annotate(
            total_sold=Sum('quantity'),
            total_revenue=Sum(F('price') * F('quantity'))
        ).order_by('-total_sold')[:10]
        
        return top_products
    # память для сохранения параметров при смене параметров
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['period'] = self.request.GET.get('period', 'all_time')
        context['start_date'] = self.request.GET.get('start_date', '')
        context['end_date'] = self.request.GET.get('end_date', '')
        return context

# статьи    
class StaffArticleList(ListView):
    model = Article
    template_name = 'staffPanel/article_list.html'
    context_object_name = 'articles'
    paginate_by = 50
    
    def get_queryset(self):
        queryset = Article.objects.all()
        
        tag_slug = self.request.GET.get('tag')
        search = self.request.GET.get('search')
        sort = self.request.GET.get('sort', 'created')
        order = self.request.GET.get('order', 'desc')
        
        if tag_slug:
            tag = get_object_or_404(Tag, slug=tag_slug)
            queryset = queryset.filter(tags__in=[tag])
        
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(content__icontains=search) |
                Q(slugarticle__icontains=search)
            )
        
        if sort == 'title':
            if order == 'asc':
                queryset = queryset.order_by('title')
            else:
                queryset = queryset.order_by('-title')
        elif sort == 'created':
            if order == 'asc':
                queryset = queryset.order_by('created')
            else:
                queryset = queryset.order_by('-created')
        elif sort == 'updated':
            if order == 'asc':
                queryset = queryset.order_by('updated')
            else:
                queryset = queryset.order_by('-updated')
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tags'] = Tag.objects.filter(article__isnull=False).distinct().order_by('name')
        return context

class StaffArticleDetail(DetailView):
    model = Article
    template_name = 'staffPanel/article_detail.html'
    context_object_name = 'article'
    slug_field = 'slugarticle'
    slug_url_kwarg = 'slug'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['related_products'] = self.object.get_related_products()
        return context

class StaffArticleCreate(CreateView):
    model = Article
    form_class = ArticleForm
    template_name = 'staffPanel/article_form.html'
    success_url = reverse_lazy('staff_articles')
    
    def form_valid(self, form):
        messages.success(self.request, "✅ Статья успешно создана")
        return super().form_valid(form)

class StaffArticleUpdate(UpdateView):
    model = Article
    form_class = ArticleForm
    template_name = 'staffPanel/article_form.html'
    slug_field = 'slugarticle'
    slug_url_kwarg = 'slug'
    
    def form_valid(self, form):
        messages.success(self.request, "✅ Статья успешно обновлена")
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('staff_article_detail', kwargs={'slug': self.object.slugarticle})

class StaffArticleDelete(DeleteView):
    model = Article
    template_name = 'staffPanel/confirm_delete.html'
    success_url = reverse_lazy('staff_articles')
    slug_field = 'slugarticle'
    slug_url_kwarg = 'slug'
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, "✅ Статья успешно удалена")
        return super().delete(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['object_name'] = f"статью '{self.object.title}'"
        return context