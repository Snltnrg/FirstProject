from django.contrib import admin, messages
from django.utils import timezone
from .models import *
from teaCoffee.forms import *

# Register your models here.

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['productname', 'brand', 'countryid', 'categoryid', 'slugproduct',]
    list_filter = ['categoryid', 'brand', 'countryid']
    search_fields = ['productname', 'brand']
    prepopulated_fields = {'slugproduct': ('productname',)}
    ordering = ['productname']

@admin.register(Orders)
class OrdersAdmin(admin.ModelAdmin):
    list_display = ['id', 'userid', 'orderstatus', 'totalamount', 'orderdate', 'paymentmethodid', 'paymentstatus', 'shippingmethodid', 'addressid', 'getPhone', 'completiondate']
    list_filter = ['orderstatus', 'orderdate', 'paymentstatus', 'shippingmethodid']
    search_fields = ['userid__userid__username', 'userid__phone', 'id']
    date_hierarchy = 'orderdate'
    list_per_page = 50
    ordering = ['-orderdate']   

    def save(self, *args, **kwargs):
        if self.orderstatus == 'CO' and not self.completiondate:
            self.completiondate = timezone.now()
        elif self.orderstatus != 'CO' and self.completiondate:
            self.completiondate = None
        super().save(*args, **kwargs)

    actions = ['mark_as_completed', 'mark_as_cancelled']   

    def mark_as_completed(self, request, queryset):
        paid_orders = queryset.exclude(orderstatus__in=['CO', 'CA']).filter(paymentstatus=True)
        updated = 0
        for order in paid_orders:
            order.orderstatus = 'CO'
            order.completiondate = timezone.now()
            order.save()
            updated += 1

        not_paid_count = queryset.exclude(orderstatus__in=['CO', 'CA']).filter(paymentstatus=False).count()
        
        if updated > 0:
            self.message_user(request, f"{updated} заказов отмечены как выполненные")
        if not_paid_count > 0:
            self.message_user(request, f"{not_paid_count} заказов не оплачены и не могут быть выполнены", messages.WARNING)
    
    mark_as_completed.short_description = "Отметить выбранные как выполненные"

    def mark_as_cancelled(self, request, queryset):
        cancelled_orders = queryset.exclude(orderstatus='CA')
        
        updated = 0
        for order in cancelled_orders:
            order.orderstatus = 'CA'
            order.save()
            updated += 1
        
        self.message_user(request, f"{updated} заказов отменены")
    
    mark_as_cancelled.short_description = "Отменить выбранные заказы"

    def getPhone(self, obj):
        return obj.userid.phone
    getPhone.short_description = 'Телефон'
    getPhone.admin_order_field = 'userid__phone'

@admin.register(Users)
class UserAdmin(admin.ModelAdmin):
    list_display = ['getUsername', 'getFirstName', 'getLastName', 'phone', 'birthday', 'getEmail', 'newsletter']
    list_filter = ['newsletter', 'birthday']
    search_fields = ['userid__username', 'userid__email', 'userid__first_name', 'phone']
    raw_id_fields = ['userid', 'addressid']
    date_hierarchy = 'userid__date_joined'

    def getUsername(self, obj):
        return obj.userid.username
    getUsername.short_description = 'Имя пользователя'
    getUsername.admin_order_field = 'userid__username'

    def getFirstName(self, obj):
        return obj.userid.first_name
    getFirstName.short_description = 'Имя'
    getFirstName.admin_order_field = 'userid__first_name'

    def getLastName(self, obj):
        return obj.userid.last_name
    getLastName.short_description = 'Фамилия'
    getLastName.admin_order_field = 'userid__last_name'

    def getEmail(self, obj):
        return obj.userid.email
    getEmail.short_description = 'Электронная почта'
    getEmail.admin_order_field = 'userid__email'

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slugarticle': ('title',)}
    list_display = ['title', 'created', 'updated']
    list_filter = ['created']
    search_fields = ['title', 'content']

admin.site.register(Productvariant)

admin.site.register(Addresses)
admin.site.register(Cart)
admin.site.register(Cartitems)
admin.site.register(Category)
admin.site.register(Manufacturerscountries)
admin.site.register(Orderitems)
admin.site.register(Paymentsmethods)
admin.site.register(Shippingmethods)