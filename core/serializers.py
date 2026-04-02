from rest_framework import serializers
from .models import Item, PurchaseInvoice, PurchaseItem, SalesInvoice, SalesItem

class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = '__all__'

class PurchaseItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = PurchaseItem
        fields = '__all__'
        read_only_fields = ('invoice',) # typically set in view

class PurchaseInvoiceSerializer(serializers.ModelSerializer):
    items = PurchaseItemSerializer(many=True)

    class Meta:
        model = PurchaseInvoice
        fields = '__all__'

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        invoice = PurchaseInvoice.objects.create(**validated_data)
        for item_data in items_data:
            PurchaseItem.objects.create(invoice=invoice, **item_data)
        return invoice

class SalesItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = SalesItem
        fields = '__all__'
        read_only_fields = ('invoice',)

class SalesInvoiceSerializer(serializers.ModelSerializer):
    items = SalesItemSerializer(many=True)

    class Meta:
        model = SalesInvoice
        fields = '__all__'

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        invoice = SalesInvoice.objects.create(**validated_data)
        for item_data in items_data:
            SalesItem.objects.create(invoice=invoice, **item_data)
        return invoice
