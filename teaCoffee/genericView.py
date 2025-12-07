from asgiref.sync import async_to_sync
from django.shortcuts import redirect, render
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.views.decorators.http import require_POST

from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm, SetPasswordForm
from django.db import transaction
from django.db.models import Min, Count, Q
from django.http import JsonResponse
from django.views.generic import ListView, DetailView
from django.utils import timezone

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from .models import Product, Productvariant, AuthUser, Users, Cart, Cartitems, Shippingmethods, Paymentsmethods, Orderitems, Orders, Category
from .forms import EditUserProfileForm, AddressForm
from .weather import weatherService
from .news import newsService


# from django.views.generic.edit import UpdateView, DeleteView, CreateView

class ProductListView(ListView):
    model = Product
    template_name = 'product_list.html'
    context_object_name = 'products'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Product.objects.all().select_related('categoryid', 'countryid').annotate(
            variants_in_stock=Count(
                'productvariant',
                filter=Q(productvariant__stockquantity__gt=0)
            ),
            min_price_in_stock=Min(
                'productvariant__price', 
                filter=Q(productvariant__stockquantity__gt=0)
            )
        )
        
        # Базовые фильтры
        category_id = self.request.GET.get('category')
        if category_id:
            queryset = queryset.filter(categoryid_id=category_id)

        tag = self.request.GET.get('tags')
        if tag:
            queryset = queryset.filter(tags__name=tag)

        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(productname__icontains=search) |
                Q(brand__icontains=search)
            )

        # Фильтр по наличию
        in_stock = self.request.GET.get('in_stock')
        if in_stock == 'true':
            queryset = queryset.filter(variants_in_stock__gt=0)

        # Сортировка
        sort = self.request.GET.get('sort', 'name_asc')
        if sort == 'name_asc':
            queryset = queryset.order_by('productname')
        elif sort == 'name_desc':
            queryset = queryset.order_by('-productname')
        elif sort == 'brand_asc':
            queryset = queryset.order_by('brand')
        elif sort == 'price_asc':
            queryset = queryset.order_by('min_price_in_stock')
        elif sort == 'price_desc':
            queryset = queryset.order_by('-min_price_in_stock')
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        page_products = context['page_obj']
        
        products_with_data = []
        for product in page_products:
            products_with_data.append({
                'product': product,
                'min_price': getattr(product, 'min_price_in_stock', None),
                'variants_count': getattr(product, 'variants_in_stock', 0),
                'in_stock': getattr(product, 'variants_in_stock', 0) > 0
            })
        
        context.update({
            'products_with_data': products_with_data,
            'all_categories': Category.objects.all(),
            'all_tags': Product.tags.all().order_by('name'),
            'selected_category': self.request.GET.get('category', ''),
            'selected_tag': self.request.GET.get('tags', ''),
            'selected_search': self.request.GET.get('search', ''),
            'selected_sort': self.request.GET.get('sort', 'name_asc'),
            'selected_in_stock': self.request.GET.get('in_stock', ''),
        })
        
        return context

class ProductDetailView(DetailView):
    model = Product
    template_name = 'teaCoffee/product_detail.html'
    context_object_name = 'product'
    slug_field = 'slugproduct'
    slug_url_kwarg = 'slug'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        variants = Productvariant.objects.filter(productid=self.object.id).order_by('price')
        
        variants_data = []
        for variant in variants:
            final_price = variant.get_discounted_price()
            
            variants_data.append({
                'variant': variant,
                'final_price': round(final_price, 2),
                'has_discount': variant.discount and variant.discount > 0
            })
        
        context['variants_data'] = variants_data
        return context

# работа с корзиной добавление
def addToCart(request, variantid):
    if not request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': False, 'message': 'неправильный запрос'})
    
    if not request.user.is_authenticated:
        return JsonResponse({'success': True, 'totalItems': 0, 'cartItems': [], 'message': 'для добавления товара пройдите авторизацию'})
    
    variant = Productvariant.objects.filter(id = variantid).first()
    if variant.stockquantity <= 0:
        return JsonResponse({'success': False, 'message': 'товара нет в наличии'})

    auser = AuthUser.objects.filter(id = request.user.id).first()
    nuser = Users.objects.filter(userid = auser).first()
    cart = Cart.objects.filter(userid = nuser).first()
    itemsInCart, itemCreate = Cartitems.objects.get_or_create(cartid = cart, productvariantid = variant, defaults={'quantity': 1})
    if not itemCreate:
        if itemsInCart.quantity + 1 > variant.stockquantity:
            return JsonResponse({'success': False, 'message': 'Достигнут лимит доступного количества'})
        else:
            itemsInCart.quantity += 1
            itemsInCart.save()
    nowCountItemsInCart = Cartitems.objects.filter(cartid=cart).count()
    return JsonResponse({'success': True,
                         'message': 'Товар добавлен в корзину' if itemCreate else 'Количество увеличено',
                         'nowCountItemsInCart': nowCountItemsInCart,
                         'currentQuantity': itemsInCart.quantity,
                         'variantid': variantid })

# вычитание
@login_required(login_url='login')
def reduceCartItem(request, variantid):
    if not request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': False, 'message': 'неправильный запрос'})
    
    variant = Productvariant.objects.filter(id = variantid).first()
    auser = AuthUser.objects.filter(id = request.user.id).first()
    nuser = Users.objects.filter(userid = auser).first()
    cart = Cart.objects.filter(userid = nuser).first()

    try:
        cartItem = Cartitems.objects.get(cartid = cart, productvariantid = variant)
    except Cartitems.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Товар не найден в корзине'})

    if cartItem.quantity > 1:
        cartItem.quantity -= 1
        cartItem.save()
        message = 'Количество уменьшено'
        currentQuantity = cartItem.quantity
    else:
        cartItem.delete()
        message = 'Товар удален из корзины'
        currentQuantity = 0

    nowCountItemsInCart = Cartitems.objects.filter(cartid = cart).count()

    return JsonResponse({
        'success': True,
        'message': message,
        'nowCountItemsInCart': nowCountItemsInCart,
        'currentQuantity': currentQuantity,
        'variantid': variantid})

# удаление
@login_required(login_url='login')
def removeFromCart(request, variantid):
    if not request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': False, 'message': 'неправильный запрос'})
    
    try:
        variant = Productvariant.objects.filter(id=variantid).first()
        auser = AuthUser.objects.filter(id=request.user.id).first()
        nuser = Users.objects.filter(userid=auser).first()
        cart = Cart.objects.filter(userid=nuser).first()

        cartItem = Cartitems.objects.get(cartid=cart, productvariantid=variant)
        cartItem.delete()

        nowCountItemsInCart = Cartitems.objects.filter(cartid=cart).count()

        return JsonResponse({
            'success': True,
            'message': 'Товар удален из корзины',
            'nowCountItemsInCart': nowCountItemsInCart,
            'currentQuantity': 0,
            'variantid': variantid
        })
    
    except Cartitems.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Товар не найден в корзине'})
    
# состояние глобального пейджа корзины (количество уникальных товаров в корзине)
def getCartState(request):
    if not request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': False, 'message': 'неправильный запрос'})
    
    if not request.user.is_authenticated:
        return JsonResponse({
            'success': True,
            'totalItems': 0,
            'cartItems': []
        })

    try:
        auser = AuthUser.objects.filter(id=request.user.id).first()
        nuser = Users.objects.filter(userid=auser).first()
        cart = Cart.objects.filter(userid=nuser).first()
        
        if cart:
            cartItems = Cartitems.objects.filter(cartid=cart)
            cartData = []
            for item in cartItems:
                cartData.append({
                    'variantId': item.productvariantid.id,
                    'quantity': item.quantity
                })
            
            return JsonResponse({
                'success': True,
                'totalItems': cartItems.count(),
                'cartItems': cartData
            })
        else:
            return JsonResponse({
                'success': True,
                'totalItems': 0,
                'cartItems': []
            })
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Ошибка загрузки корзины'
        })

# подготовка заказа переданного из корзины
@login_required(login_url='login')
def cartPrepareOrder(request):
    try:
        auser = AuthUser.objects.get(id=request.user.id)
        nuser = Users.objects.get(userid=auser)
        selectedItems = request.GET.get('items', '')

        if not selectedItems:
            return redirect('personalCart')
        
        variantsList = [int(id) for id in selectedItems.split(',') if id.isdigit()]

        cart = Cart.objects.get(userid=nuser)
        cartItems = Cartitems.objects.filter(cartid=cart, productvariantid__id__in=variantsList).select_related('productvariantid__productid')

        if not cartItems.exists():
            messages.error(request, 'Выбранные товары не найдены в корзине')
            return redirect('personalCart')
        
        unavailableItems = []
        totalAmount = 0
        OrderitemsData = []

        for item in cartItems:
            variant = item.productvariantid

            if item.quantity > variant.stockquantity:
                unavailableItems.append({
                    'name': variant.productid.productname,
                    'weight': variant.weight,
                    'requested': item.quantity,
                    'available': variant.stockquantity
                })
                continue

            price = variant.get_discounted_price()
            itemSubTotal = price * item.quantity
            totalAmount += itemSubTotal

            OrderitemsData.append({
                'item': item,
                'variant': variant,
                'quantity': item.quantity,
                'price': price,
                'subTotal': itemSubTotal
            })

        if unavailableItems:
            messages.error(request, 'Некоторые товары недоступны в запрошенном количестве')
            return redirect('personalCart')
        shippingMethods = Shippingmethods.objects.all()
        paymentsMethods = Paymentsmethods.objects.all()

        context = {
            'orderItems': OrderitemsData,
            'totalAmount': totalAmount,
            'shippingMethods': shippingMethods,
            'paymentsMethods': paymentsMethods,
            'variantsList': variantsList,
            'nuser': nuser
        }
        return render(request, 'teaCoffee/prepareOrder.html', context)

    except (Users.DoesNotExist, Cart.DoesNotExist):
        messages.error(request, 'Корзина не найдена')
        return redirect('personalCart')
    except Exception as e:
        messages.error(request, f'Ошибка при оформлении заказа: {str(e)}')
        return redirect('personalCart')
    
# оформление заказа
@login_required(login_url='login')
@require_POST
@transaction.atomic
def createOrder(request):
    try:
        auser = AuthUser.objects.filter(id=request.user.id).first()
        nuser = Users.objects.filter(userid=auser).first()

        variantsList = request.POST.get('variantsList', '').split(',')
        shippingMethod = request.POST.get('shipping_method')
        paymentMethod = request.POST.get('payment_method')
        deliveryAddress = request.POST.get('delivery_address', '').strip()

        if not variantsList or not shippingMethod or not paymentMethod or not deliveryAddress:
            messages.error(request, 'не все поля заполнены')
            return redirect('personalCart')
        
        sid = transaction.savepoint()
        
        cart = Cart.objects.get(userid=nuser)
        cartItems = Cartitems.objects.filter(cartid=cart, productvariantid__id__in=[int(id) for id in variantsList if id]).select_related('productvariantid__productid')

        order = Orders(
            userid = nuser,
            orderstatus = Orders.Status.NEW,
            totalamount = 0,
            orderdate = timezone.now(),
            addressid = nuser.addressid,
            shippingmethodid_id = shippingMethod,
            paymentmethodid_id = paymentMethod,
            paymentstatus = False,
            textaddress = deliveryAddress)

        order.save()

        correctTotalAmount = 0
        
        for item in cartItems:
            variant = item.productvariantid

            if variant.stockquantity < item.quantity:
                transaction.savepoint_rollback(sid)
                messages.error(request, f'Недостаточно товара "{variant.productid.name}" на складе')
                return redirect('personalCart')
            
            finalPrice = variant.get_discounted_price()

            orderItem = Orderitems(
                orderid = order,
                productvariantid = variant,
                quantity = item.quantity,
                price = finalPrice)
            
            orderItem.save()
            variant.stockquantity -= item.quantity
            variant.save()
            correctTotalAmount += finalPrice * item.quantity
            item.delete()
        
        order.totalamount = correctTotalAmount
        order.save()
        cart.modifieddate = timezone.now()
        cart.save()

        transaction.savepoint_commit(sid)
        return redirect('orderList')
    except Exception as e:
        return redirect('personalCart')

# редактирование профиля и адреса
@login_required
def editProfile(request):
    auser = AuthUser.objects.filter(id=request.user.id).first()
    nuser = Users.objects.filter(userid=auser).first()
    address = nuser.addressid

    if request.method == 'POST':
        if 'userProfileSubmit' in request.POST:
            userForm = EditUserProfileForm(request.POST, instance=nuser, auth_user=auser)
            addressForm = AddressForm(instance=address)

            if userForm.is_valid():
                auser.first_name = userForm.cleaned_data['first_name']
                auser.last_name = userForm.cleaned_data['last_name']
                auser.email = userForm.cleaned_data['email']

                auser.save()
                userForm.save()

                messages.success(request, 'Профиль успешно обновлен!')
                return redirect('editProfile')
            
        elif 'addressSubmit' in request.POST:
            userForm = EditUserProfileForm(instance=nuser, auth_user=auser)
            addressForm = AddressForm(request.POST, instance=address)
            
            if addressForm.is_valid():
                if address:
                    addressForm.save()
                else:
                    newAddress = addressForm.save()
                    nuser.addressid = newAddress
                    nuser.save()
                    
                messages.success(request, 'Адрес успешно сохранен!')
                return redirect('editProfile')
    else:
        userForm = EditUserProfileForm(instance=nuser, auth_user=auser)
        addressForm = AddressForm(instance=address)

    context = {
        'user_form': userForm,
        'address_form': addressForm,
        'auth_user': auser,
    }
    return render(request, 'teaCoffee/edit_profile.html', context)

# смена пароля
@login_required
def changePassword(request):
    success = False
    
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            form.save()
            # обновление данных для сохранения пользователя в сессии
            update_session_auth_hash(request, form.user)
            success = True
            form = PasswordChangeForm(user=request.user)
    else:
        form = PasswordChangeForm(user=request.user)
    
    context = {'form': form, 'success': success}
    return render(request, 'teaCoffee/changePassword.html', context)

# сброс пароля
def passwordReset(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        auser = AuthUser.objects.filter(email=email, is_active=True).first()
        # генерация токкена
        if auser:
            token = default_token_generator.make_token(auser)
            uid = urlsafe_base64_encode(force_bytes(auser.pk))
            
            reset_url = f"{request.scheme}://{request.get_host()}/password-reset/{uid}/{token}/"

            send_mail(
                'Восстановление пароля на сайте Tea&Coffee',
                f'Для восстановления пароля перейдите по ссылке: {reset_url}\n\nВаш логин: {auser.username}\n\nЕсли вы не запрашивали восстановление пароля, игнорируйте это сообщение.',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            
        return redirect('passwordResetDone')
    
    return render(request, 'passwordReset/passwordReset.html')

# сообщаем что письмо отправленно независсимо от существования пользователя
def passwordResetDone(request):
    return render(request, 'passwordReset/passwordResetDone.html')

# проверяем токкен и ссылку для изменения пароля
def passwordResetConfirm(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        auser = AuthUser.objects.filter(id=uid).first()
    except:
        auser = None
    
    if auser and default_token_generator.check_token(auser, token):
        if request.method == 'POST':
            form = SetPasswordForm(auser, request.POST)
            if form.is_valid():
                form.save()
                return redirect('passwordResetComplete')
        else:
            form = SetPasswordForm(auser)
        
        return render(request, 'passwordReset/passwordResetConfirm.html', {
            'form': form,
            'validlink': True
        })
    else:
        return render(request, 'passwordReset/passwordResetConfirm.html', {'validlink': False})

def passwordResetComplete(request):
    return render(request, 'passwordReset/passwordResetComplete.html')

# Работа погодного виджета
def weatherData(request):
    city = request.GET.get('city', 'Москва')
    
    data = async_to_sync(weatherService.getWeather)(city=city)
    current = weatherService.getCurrentWeather(data)

    return JsonResponse({
        'success': current is not None,
        'data': current,
        'city': city
    })

# новостная лента
# def newsData(request):
#     # Временная заглушка для экономии запросов
#     return JsonResponse({
#         'success': False, 
#         'news_articles': []
#     })

# что бы не тратить лимит
def newsData(request):
    news_articles = newsService.get_news()
    
    return JsonResponse({
        'success': len(news_articles) > 0,
        'news_articles': news_articles
    })