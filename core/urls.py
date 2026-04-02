from django.urls import path
from .views import (
    ItemListAPIView, ItemDetailAPIView,
    PurchaseInvoiceListAPIView, PurchaseInvoiceDetailAPIView,
    SalesInvoiceListAPIView, SalesInvoiceDetailAPIView,
    BillUploadAPIView
)

urlpatterns = [
    # Item Endpoints
    path('api/items/', ItemListAPIView.as_view(), name='item-list'),
    path('api/items/<int:pk>/', ItemDetailAPIView.as_view(), name='item-detail'),
    
    # Purchase Invoice Endpoints
    path('api/purchases/', PurchaseInvoiceListAPIView.as_view(), name='purchase-list'),
    path('api/purchases/<int:pk>/', PurchaseInvoiceDetailAPIView.as_view(), name='purchase-detail'),

    # Sales Invoice Endpoints
    path('api/sales/', SalesInvoiceListAPIView.as_view(), name='sales-list'),
    path('api/sales/<int:pk>/', SalesInvoiceDetailAPIView.as_view(), name='sales-detail'),

    # AI Bill Processing Endpoint
    path('api/upload-bill/', BillUploadAPIView.as_view(), name='upload-bill'),
]
