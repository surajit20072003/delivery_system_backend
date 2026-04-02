from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, EmployeeProfile, Attendance, Item, PurchaseInvoice, PurchaseItem, SalesInvoice, SalesItem

admin.site.register(User, UserAdmin)
admin.site.register(EmployeeProfile)
admin.site.register(Attendance)
admin.site.register(Item)


class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 1


@admin.register(PurchaseInvoice)
class PurchaseInvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_no', 'supplier_name', 'invoice_date', 'grand_total')
    inlines = [PurchaseItemInline]


class SalesItemInline(admin.TabularInline):
    model = SalesItem
    extra = 1


@admin.register(SalesInvoice)
class SalesInvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_no', 'customer', 'invoice_date', 'grand_total')
    inlines = [SalesItemInline]