from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('employee', 'Employee'),
        ('customer', 'Customer'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')

class EmployeeProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employee_profile')
    phone_number = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.user.username} Profile"

class Attendance(models.Model):
    STATUS_CHOICES = (
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('leave', 'Leave')
    )
    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='present')
    
    class Meta:
        unique_together = ('employee', 'date')

class Item(models.Model):
    description = models.CharField(max_length=255)
    hsn_code = models.CharField(max_length=50)
    uom = models.CharField(max_length=50, default='CASE')
    mrp_per_bottle = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    cgst_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    sgst_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    cess_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    current_stock = models.IntegerField(default=0)

    class Meta:
        unique_together = ('description', 'hsn_code')

    def __str__(self):
        return f"{self.description} ({self.hsn_code})"

class PurchaseInvoice(models.Model):
    supplier_name = models.CharField(max_length=255)
    supplier_gstin = models.CharField(max_length=50, null=True, blank=True)
    invoice_no = models.CharField(max_length=100)
    invoice_date = models.DateField()
    time_of_preparation = models.TimeField(null=True, blank=True)
    time_of_supply = models.TimeField(null=True, blank=True)
    e_way_bill_no = models.CharField(max_length=100, null=True, blank=True)
    e_way_bill_date = models.DateField(null=True, blank=True)
    vehicle_no = models.CharField(max_length=100, null=True, blank=True)
    vehicle_type = models.CharField(max_length=100, null=True, blank=True)
    transporter_name = models.CharField(max_length=255, null=True, blank=True)
    lr_no = models.CharField(max_length=100, null=True, blank=True)
    customer_po_no = models.CharField(max_length=100, null=True, blank=True)
    customer_po_date = models.DateField(null=True, blank=True)
    irn = models.CharField(max_length=255, null=True, blank=True)
    place_of_supply = models.CharField(max_length=255, null=True, blank=True)

    total_taxable_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    total_cgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    total_sgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    total_cess_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    grand_total = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    def __str__(self):
        return f"Invoice {self.invoice_no} by {self.supplier_name}"

class PurchaseItem(models.Model):
    invoice = models.ForeignKey(PurchaseInvoice, on_delete=models.CASCADE, related_name='items')
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    batch_no = models.CharField(max_length=100)
    mfg_date = models.DateField(null=True, blank=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    rate = models.DecimalField(max_digits=10, decimal_places=2)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    spl_discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    taxable_amount = models.DecimalField(max_digits=12, decimal_places=2)
    cgst_amount = models.DecimalField(max_digits=10, decimal_places=2)
    sgst_amount = models.DecimalField(max_digits=10, decimal_places=2)
    cess_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_item_amount = models.DecimalField(max_digits=12, decimal_places=2)

    def save(self, *args, **kwargs):
        # Update stock on creation
        if not self.pk:
            self.item.current_stock += int(self.quantity)
            self.item.save()
        super().save(*args, **kwargs)

class SalesInvoice(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sales_invoices')
    invoice_no = models.CharField(max_length=100, unique=True)
    invoice_date = models.DateField(auto_now_add=True)

    total_taxable_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    total_cgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    total_sgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    total_cess_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    grand_total = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    def __str__(self):
        return f"Sales Invoice {self.invoice_no} to {self.customer.username}"

class SalesItem(models.Model):
    invoice = models.ForeignKey(SalesInvoice, on_delete=models.CASCADE, related_name='items')
    item = models.ForeignKey(Item, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    rate = models.DecimalField(max_digits=10, decimal_places=2)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    taxable_amount = models.DecimalField(max_digits=12, decimal_places=2)
    cgst_amount = models.DecimalField(max_digits=10, decimal_places=2)
    sgst_amount = models.DecimalField(max_digits=10, decimal_places=2)
    cess_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_item_amount = models.DecimalField(max_digits=12, decimal_places=2)

    def save(self, *args, **kwargs):
        # Update stock on creation
        if not self.pk:
            if self.item.current_stock >= int(self.quantity):
                self.item.current_stock -= int(self.quantity)
                self.item.save()
            else:
                raise ValueError(f"Not enough stock for {self.item.description}")
        super().save(*args, **kwargs)

class BillDocument(models.Model):
    image = models.ImageField(upload_to='uploaded_bills/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_processed = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Uploaded Bill #{self.id} on {self.uploaded_at.date()}"
