# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models
from django.core.validators import *
from django.urls import reverse
from teaCoffee.validators import *
from taggit.managers import TaggableManager
from django.contrib.auth.hashers import make_password
from django.contrib.auth.hashers import check_password
from django.utils import timezone

class Addresses(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    city = models.CharField(db_column='City', max_length=100, db_collation='Cyrillic_General_CI_AS', verbose_name='Город')  # Field name made lowercase.
    street = models.CharField(db_column='Street', max_length=100, db_collation='Cyrillic_General_CI_AS', verbose_name='Улица')  # Field name made lowercase.
    house = models.CharField(db_column='House', max_length=20, db_collation='Cyrillic_General_CI_AS', verbose_name='Дом')  # Field name made lowercase.
    building = models.CharField(db_column='Building', max_length=20, db_collation='Cyrillic_General_CI_AS', blank=True, null=True, verbose_name='Корпус')  # Field name made lowercase.
    entrance = models.CharField(db_column='Entrance', max_length=20, db_collation='Cyrillic_General_CI_AS', blank=True, null=True, verbose_name='Подъезд')  # Field name made lowercase.
    floor = models.CharField(db_column='Floor', max_length=20, db_collation='Cyrillic_General_CI_AS', blank=True, null=True, verbose_name='Этаж')  # Field name made lowercase.
    apartment = models.CharField(db_column='Apartment', max_length=20, db_collation='Cyrillic_General_CI_AS', blank=True, null=True, verbose_name='Квартира')  # Field name made lowercase.
    postindex = models.CharField(db_column='PostIndex', max_length=255, db_collation='Cyrillic_General_CI_AS', blank=True, null=True, verbose_name='Почтовый индекс')  # Field name made lowercase.
    additionalinfo = models.CharField(db_column='AdditionalInfo', max_length=255, db_collation='Cyrillic_General_CI_AS', blank=True, null=True, verbose_name='Дополнительная информация')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'Addresses'
        verbose_name = 'Адрес'
        verbose_name_plural = 'Адреса'

    def __str__(self):
        fullAdres = []
        if self.postindex:
            fullAdres.append(self.postindex)
        fullAdres.extend([self.city, self.street, self.house])
        if self.building:
            fullAdres.append(f"корп. {self.building}")
        if self.entrance:
            fullAdres.append(f"под. {self.entrance}")
        if self.floor:
            fullAdres.append(f"эт. {self.floor}")
        if self.apartment:
            fullAdres.append(f"кв. {self.apartment}")
        return ", ".join(fullAdres)

class Article(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    title = models.CharField(db_column='Title', max_length=150, db_collation='Cyrillic_General_CI_AS', verbose_name='Название')  # Field name made lowercase.
    content = models.TextField(db_column='Content', db_collation='Cyrillic_General_CI_AS', verbose_name='Содержание')  # Field name made lowercase. This field type is a guess.
    slugarticle = models.SlugField(db_column='SlugArticle', unique=True, max_length=150, db_collation='Cyrillic_General_CI_AS', verbose_name='Слаг Статьи')  # Field name made lowercase.
    created = models.DateTimeField(db_column='Created', default=timezone.now, verbose_name='Дата публикации')  # Field name made lowercase.
    updated = models.DateTimeField(db_column='Updated', blank=True, null=True, auto_now=True, verbose_name='Дата изменения')  # Field name made lowercase.
    tags = TaggableManager()

    class Meta:
        managed = False
        db_table = 'Article'
        verbose_name = 'Статья'
        verbose_name_plural = 'Статьи'
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('articleDetail', args=[self.slugarticle])
    
    def get_related_products(self):
        article_tags_ids = self.tags.values_list('id', flat=True)
        return Product.objects.filter(tags__in=article_tags_ids).order_by('?')[:10]


class Cart(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    userid = models.OneToOneField('Users', on_delete=models.CASCADE, db_column='UserId', verbose_name='Пользователь корзины')  # Field name made lowercase.
    modifieddate = models.DateTimeField(db_column='ModifiedDate', verbose_name='Дата последнего изменения')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'Cart'
        verbose_name = 'Корзина'
        verbose_name_plural = 'Корзины'
    def __str__(self):
        return f'пользователь {self.userid}'


class Cartitems(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    cartid = models.ForeignKey(Cart, on_delete=models.CASCADE, db_column='CartId', verbose_name='Пользователь')  # Field name made lowercase.
    productvariantid = models.ForeignKey('Productvariant', models.DO_NOTHING, db_column='ProductVariantId', verbose_name='Товар')  # Field name made lowercase.
    quantity = models.IntegerField(db_column='Quantity', verbose_name='Количество')  # Field name made lowercase.
    addeddate = models.DateTimeField(db_column='AddedDate', verbose_name='Дата добавления', auto_now_add=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'CartItems'
        verbose_name = 'Товар в корзине'
        verbose_name_plural = 'Товары в корзине'
    
    def __str__(self):
        return f'{self.cartid} добавил {self.productvariantid} количестве: {self.quantity}, {self.addeddate}'


class Category(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    categoryname = models.CharField(db_column='CategoryName', unique=True, max_length=50, db_collation='Cyrillic_General_CI_AS', verbose_name='Категория товара')  # Field name made lowercase.
    slugcategory = models.CharField(db_column='SlugCategory', unique=True, max_length=50, db_collation='Cyrillic_General_CI_AS', verbose_name='слаг категории')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'Category'
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return f"{self.categoryname}"


class Manufacturerscountries(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    country = models.CharField(db_column='Country', unique=True, max_length=255, db_collation='Cyrillic_General_CI_AS', verbose_name = 'Страна производитель')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'ManufacturersCountries'
        verbose_name = 'Страна производитель'
        verbose_name_plural = 'Страны производители'

    def __str__(self):
        return f"{self.country}"


class Orderitems(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    orderid = models.ForeignKey('Orders', models.DO_NOTHING, db_column='OrderId', verbose_name='номер заказа')  # Field name made lowercase.
    productvariantid = models.ForeignKey('Productvariant', models.DO_NOTHING, db_column='ProductVariantId', verbose_name='товар')  # Field name made lowercase.
    quantity = models.IntegerField(db_column='Quantity', verbose_name='Количество')  # Field name made lowercase.
    price = models.DecimalField(db_column='Price', max_digits=10, decimal_places=2, verbose_name='цена за единицу товара')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'OrderItems'
        verbose_name = 'Товар в заказе'
        verbose_name_plural = 'Товары в заказе'

    def __str__(self):
        return f"ID заказа: {self.orderid.id}, {self.orderid.userid} - {self.productvariantid} - количество: {self.quantity} - цена за единицу товара: {self.price}"


class Orders(models.Model):

    class Status(models.TextChoices):
        NEW = 'NE', 'Новый'
        CONFIRMED = 'CF', 'Подтвержден'
        PROCESSING = 'PR', 'Собирается'
        SHIPPED = 'SH', 'Передан в доставку'
        READY = 'RY', 'Готов к выдаче'
        COMPLETED = 'CO', 'Выполнен'
        CANCELLED = 'CA', 'Отменен'
        REFUND = 'RE', 'Возврат'
        PROBLEM = 'PB', 'Возникла проблема'

    id = models.AutoField(db_column='ID', primary_key=True, verbose_name='Номер заказа')  # Field name made lowercase.
    userid = models.ForeignKey('Users', models.DO_NOTHING, db_column='UserId', verbose_name='заказчик')  # Field name made lowercase.
    orderstatus = models.CharField(db_column='OrderStatus', max_length=2, db_collation='Cyrillic_General_CI_AS', choices=Status.choices, default=Status.NEW, verbose_name='Статус заказа')  # Field name made lowercase.
    totalamount = models.DecimalField(db_column='TotalAmount', max_digits=10, decimal_places=2, verbose_name='Общая сумма заказа')  # Field name made lowercase.
    orderdate = models.DateTimeField(db_column='OrderDate', verbose_name='Дата заказа')  # Field name made lowercase.
    addressid = models.ForeignKey(Addresses, models.DO_NOTHING, db_column='AddressId', blank=True, null=True, verbose_name='Адресс доставки')  # Field name made lowercase.
    shippingmethodid = models.ForeignKey('Shippingmethods', models.DO_NOTHING, db_column='ShippingMethodId', verbose_name='Способ доставки')  # Field name made lowercase.
    paymentmethodid = models.ForeignKey('Paymentsmethods', models.DO_NOTHING, db_column='PaymentMethodId', verbose_name='Способ оплаты')  # Field name made lowercase.
    paymentstatus = models.BooleanField(db_column='PaymentStatus', verbose_name='статус оплаты')  # Field name made lowercase.
    completiondate = models.DateTimeField(db_column='CompletionDate', blank=True, null=True, verbose_name='дата выполнения заказа')  # Field name made lowercase.
    textaddress = models.TextField(db_column='textAddress', db_collation='Cyrillic_General_CI_AS', blank=True, null=True)  # Field name made lowercase.


    class Meta:
        managed = False
        db_table = 'Orders'
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'


class Paymentsmethods(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    paymentmethod = models.CharField(db_column='PaymentMethod', unique=True, max_length=70, db_collation='Cyrillic_General_CI_AS', verbose_name='Способ оплаты')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'PaymentsMethods'
        verbose_name = 'Способ оплаты'
        verbose_name_plural = 'Способы оплаты'

    def __str__(self):
        return f"{self.paymentmethod}"

class Product(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    productname = models.CharField(db_column='ProductName', max_length=150, db_collation='Cyrillic_General_CI_AS', verbose_name='название товара')  # Field name made lowercase.
    brand = models.CharField(db_column='Brand', max_length=150, db_collation='Cyrillic_General_CI_AS', verbose_name='название бренда')  # Field name made lowercase.
    slugproduct = models.SlugField(db_column='SlugProduct', unique=True, max_length=150, db_collation='Cyrillic_General_CI_AS', verbose_name='URL адрес товара')  # Field name made lowercase.
    image = models.ImageField(db_column='Image', verbose_name='изображение товара', upload_to='productsImage/')  # Field name made lowercase.
    description = models.TextField(db_column='Description', db_collation='Cyrillic_General_CI_AS', verbose_name='Описание товара')  # Field name made lowercase.
    structure = models.TextField(db_column='Structure', db_collation='Cyrillic_General_CI_AS', verbose_name='Состав')  # Field name made lowercase.
    categoryid = models.ForeignKey(Category, models.DO_NOTHING, db_column='CategoryId', verbose_name='Категория товара')  # Field name made lowercase.
    countryid = models.ForeignKey(Manufacturerscountries, models.DO_NOTHING, db_column='CountryId', verbose_name='страна изготовитель')  # Field name made lowercase.
    tags = TaggableManager()

    class Meta:
        managed = False
        db_table = 'Product'
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
    
    def __str__(self):
        return f" {self.productname} - {self.brand} - {self.countryid.country} - {self.categoryid} - {self.slugproduct}"
    
    def get_absolute_url(self):
        return reverse('productDetail', args=[self.slugproduct])
    
    def get_related_articles(self):
        product_tags_ids = self.tags.values_list('id', flat=True)
        return Article.objects.filter(tags__in=product_tags_ids).distinct()


class Productvariant(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    productid = models.ForeignKey(Product, models.DO_NOTHING, db_column='ProductId', verbose_name='Исходный товар')  # Field name made lowercase.
    weight = models.IntegerField(db_column='Weight', verbose_name='Вес фасовки (г)')  # Field name made lowercase.
    price = models.DecimalField(db_column='Price', max_digits=10, decimal_places=2, verbose_name='Цена')  # Field name made lowercase.
    stockquantity = models.IntegerField(db_column='StockQuantity', verbose_name='Количество на складе')  # Field name made lowercase.
    sku = models.CharField(db_column='Sku', unique=True, max_length=100, db_collation='Cyrillic_General_CI_AS', verbose_name='Артикул(SKU)')  # Field name made lowercase.
    discount = models.IntegerField(db_column='Discount', verbose_name='Скидка')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'ProductVariant'
        verbose_name = 'Вариант фасовки товара'
        verbose_name_plural = 'Варианты фасовки товара'
    
    def get_discounted_price(self):
        if self.discount > 0:
            return self.price * (100 - self.discount) / 100
        return self.price
    
    def __str__(self):
        return f"{self.productid.productname} - {self.weight}г - Артикл: {self.sku}"


class Shippingmethods(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    shippingmethod = models.CharField(db_column='ShippingMethod', unique=True, max_length=50, db_collation='Cyrillic_General_CI_AS', verbose_name='Способ доставки')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'ShippingMethods'
        verbose_name = 'Способ доставки'
        verbose_name_plural = 'Способы доставки'

    def __str__(self):
        return f"{self.shippingmethod}"


class Users(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    phone = models.CharField(db_column='Phone', max_length=20, db_collation='Cyrillic_General_CI_AS', blank=True, null=True, verbose_name='Номер телефона')  # Field name made lowercase.
    addressid = models.ForeignKey(Addresses, models.DO_NOTHING, db_column='AddressId', blank=True, null=True, verbose_name='Адрес')  # Field name made lowercase.
    newsletter = models.BooleanField(db_column='Newsletter', verbose_name='Подписка на рассылку')  # Field name made lowercase.
    userid = models.OneToOneField('AuthUser', models.DO_NOTHING, db_column='UserId')  # Field name made lowercase.
    birthday = models.DateField(db_column='Birthday', blank=True, null=True, verbose_name='День рожденья')  # Field name made lowercase.
    profilepicture = models.TextField(db_column='ProfilePicture', db_collation='Cyrillic_General_CI_AS', blank=True, null=True, verbose_name='Фото профиля')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'Users'
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        base_user = self.userid
        if base_user.first_name and base_user.last_name:
            return f"{base_user.first_name} {base_user.last_name} ({base_user.username})"
        return base_user.username


class AuthGroup(models.Model):
    name = models.CharField(unique=True, max_length=150, db_collation='Cyrillic_General_CI_AS')

    class Meta:
        managed = False
        db_table = 'auth_group'


class AuthGroupPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    group = models.ForeignKey(AuthGroup, models.DO_NOTHING)
    permission = models.ForeignKey('AuthPermission', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_group_permissions'
        unique_together = (('group', 'permission'),)


class AuthPermission(models.Model):
    name = models.CharField(max_length=255, db_collation='Cyrillic_General_CI_AS')
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING)
    codename = models.CharField(max_length=100, db_collation='Cyrillic_General_CI_AS')

    class Meta:
        managed = False
        db_table = 'auth_permission'
        unique_together = (('content_type', 'codename'),)


class AuthUser(models.Model):
    password = models.CharField(max_length=128, db_collation='Cyrillic_General_CI_AS')
    last_login = models.DateTimeField(blank=True, null=True)
    is_superuser = models.BooleanField()
    username = models.CharField(unique=True, max_length=150, db_collation='Cyrillic_General_CI_AS')
    first_name = models.CharField(max_length=150, db_collation='Cyrillic_General_CI_AS')
    last_name = models.CharField(max_length=150, db_collation='Cyrillic_General_CI_AS')
    email = models.CharField(max_length=254, db_collation='Cyrillic_General_CI_AS')
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'auth_user'

    def __str__(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name} ({self.username})"
        return self.username
    
    def get_email_field_name(self):
        return 'email'
    
    def get_username(self):
        return self.username
    
    def set_password(self, raw_password):
        self.password = make_password(raw_password)
        self.save()
    
    def check_password(self, raw_password):
        return check_password(raw_password, self.password)


class AuthUserGroups(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)
    group = models.ForeignKey(AuthGroup, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_user_groups'
        unique_together = (('user', 'group'),)


class AuthUserUserPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)
    permission = models.ForeignKey(AuthPermission, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_user_user_permissions'
        unique_together = (('user', 'permission'),)


class DjangoAdminLog(models.Model):
    action_time = models.DateTimeField()
    object_id = models.TextField(db_collation='Cyrillic_General_CI_AS', blank=True, null=True)
    object_repr = models.CharField(max_length=200, db_collation='Cyrillic_General_CI_AS')
    action_flag = models.SmallIntegerField()
    change_message = models.TextField(db_collation='Cyrillic_General_CI_AS')
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING, blank=True, null=True)
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'django_admin_log'


class DjangoContentType(models.Model):
    app_label = models.CharField(max_length=100, db_collation='Cyrillic_General_CI_AS')
    model = models.CharField(max_length=100, db_collation='Cyrillic_General_CI_AS')

    class Meta:
        managed = False
        db_table = 'django_content_type'
        unique_together = (('app_label', 'model'),)


class DjangoMigrations(models.Model):
    id = models.BigAutoField(primary_key=True)
    app = models.CharField(max_length=255, db_collation='Cyrillic_General_CI_AS')
    name = models.CharField(max_length=255, db_collation='Cyrillic_General_CI_AS')
    applied = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_migrations'


class DjangoSession(models.Model):
    session_key = models.CharField(primary_key=True, max_length=40, db_collation='Cyrillic_General_CI_AS')
    session_data = models.TextField(db_collation='Cyrillic_General_CI_AS')
    expire_date = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_session'


class Sysdiagrams(models.Model):
    name = models.CharField(max_length=128, db_collation='Cyrillic_General_CI_AS')
    principal_id = models.IntegerField()
    diagram_id = models.AutoField(primary_key=True)
    version = models.IntegerField(blank=True, null=True)
    definition = models.BinaryField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'sysdiagrams'
        unique_together = (('principal_id', 'name'),)
