from datetime import datetime
from django.shortcuts import render, redirect, get_object_or_404
from teaCoffee.models import Users, AuthUser, Cart, Cartitems, Orders, Orderitems, Article
from teaCoffee.forms import *
from django.contrib import auth
from django.contrib.auth import authenticate
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from taggit.models import Tag


# Create your views here.
def baseData(request):
    return render(request, 'main.html')

# страница регистрации
def register(request):
    form = RegisterUserForm()
    if request.method == 'POST':
        form = RegisterUserForm(request.POST)
        if form.is_valid():
            form.save()
            user = AuthUser.objects.filter(username = request.POST.get('username')).first()
            myUser = Users(userid = user, newsletter = 0)
            myUser.save()
            dateNow = datetime.now()
            cart = Cart(userid = myUser, modifieddate = dateNow)
            cart.save()
            return redirect('login')
    context = {'registerform': form}
    return render(request, 'teaCoffee/register.html', context)

# страница логина
def login(request):
    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request, data = request.POST)
        if form.is_valid():
            username = request.POST.get('username')
            password = request.POST.get('password')
            user = authenticate(request, username=username, password=password)

            if user is not None:
                auth.login(request, user)
                return redirect('personalCabinet')
    context = {'loginform': form}
    return render(request, 'teaCoffee/login.html', context)

# выход из сессии

# @login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def logout(request):
    auth.logout(request)
    return redirect('home')

# страница личного кабинета
@login_required(login_url='login')
def personalCabinet(request):
    return render(request, 'teaCoffee/personalCabinet.html')

# страница корзины
@login_required(login_url='login')
def personalCart(request):
    try:
        nuser = Users.objects.get(userid=request.user.id)
        cart = Cart.objects.get(userid=nuser)
        cartItems = Cartitems.objects.filter(cartid=cart).select_related('productvariantid__productid')
        outItems = []
        for item in cartItems:
            variant = item.productvariantid
            availableQuantity = variant.stockquantity

            # экспериментальная часть
            if item.quantity > availableQuantity:
                if availableQuantity > 0:
                    item.quantity = availableQuantity
                    item.save()
                else:
                    outItems.append({
                        'name': variant.productid.productname,
                        'weight': variant.weight
                    })
                    item.delete()
                    continue

            if variant.discount > 0:
                finalPrice = variant.get_discounted_price()
                item.finalPrice = finalPrice
                item.totalPrice = finalPrice * item.quantity
                item.originalTotal = variant.price * item.quantity
                item.originalPricePerItem = variant.price
                item.hasDiscount = True
            else:
                item.finalPrice = variant.price
                item.totalPrice = variant.price * item.quantity
                item.hasDiscount = False

        context = {
            'cartItems': cartItems,
            'outItems': outItems,
        }

    except (Users.DoesNotExist, Cart.DoesNotExist):
        context = {
            'cartItems': [],
            'outItems': []
        }

    return render(request, 'teaCoffee/personalCart.html', context)

@login_required(login_url='login')
def orderList(request):
    auser = AuthUser.objects.get(id=request.user.id)
    nuser = Users.objects.get(userid=auser)

    orders = Orders.objects.filter(userid=nuser).order_by('-orderdate')
    context = {
        'orders': orders
    }
    return render(request, 'teaCoffee/order_list.html', context)

@login_required(login_url='login')
def orderDetail(request, orderid):
    auser = AuthUser.objects.get(id=request.user.id)
    nuser = Users.objects.get(userid=auser)
    order = Orders.objects.get(id=orderid, userid=nuser)
    orderItems = Orderitems.objects.filter(orderid=order).select_related('productvariantid__productid')
    itemsCount = sum(item.quantity for item in orderItems)

    orderItemsUpgrate = []
    for item in orderItems:
        item.total_price = item.price * item.quantity
        orderItemsUpgrate.append(item)
    context = {
        'order': order,
        'orderItems': orderItemsUpgrate,
        'itemsCount': itemsCount
    }
    return render(request, 'teaCoffee/order_detail.html', context)

# страница статей
def articleList(request):
    articles = Article.objects.all().order_by('title')
    
    tag_slug = request.GET.get('tag')
    tag = None
    
    if tag_slug:
        tag = get_object_or_404(Tag, slug=tag_slug)
        articles = articles.filter(tags__in=[tag])
    
    return render(request, 'teaCoffee/article_list.html', {
        'articles': articles,
        'tag': tag
    })

# детали статей
def articleDetail(request, slugarticle):
    article = get_object_or_404(Article, slugarticle=slugarticle)
    related_products = article.get_related_products()
    
    return render(request, 'teaCoffee/article_detail.html', {
        'article': article,
        'related_products': related_products
    })


# страница о нас
def about(request):
    return render(request, 'teaCoffee/about.html')

# страница 404
def page_404(request, exception):
    return render(request, '404.html', status=404)