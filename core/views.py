from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import Item, PurchaseInvoice, SalesInvoice
from .serializers import ItemSerializer, PurchaseInvoiceSerializer, SalesInvoiceSerializer
import json
import google.generativeai as genai
import os
from PIL import Image
# ====== ITEM CRUD ======
class ItemListAPIView(APIView):
    def get(self, request):
        items = Item.objects.all()
        serializer = ItemSerializer(items, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ItemSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ItemDetailAPIView(APIView):
    def get_object(self, pk):
        return get_object_or_404(Item, pk=pk)

    def get(self, request, pk):
        item = self.get_object(pk)
        serializer = ItemSerializer(item)
        return Response(serializer.data)

    def put(self, request, pk):
        item = self.get_object(pk)
        serializer = ItemSerializer(item, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        item = self.get_object(pk)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

# ====== PURCHASE INVOICE CRUD ======
class PurchaseInvoiceListAPIView(APIView):
    def get(self, request):
        invoices = PurchaseInvoice.objects.prefetch_related('items').all()
        serializer = PurchaseInvoiceSerializer(invoices, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = PurchaseInvoiceSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class PurchaseInvoiceDetailAPIView(APIView):
    def get_object(self, pk):
        return get_object_or_404(PurchaseInvoice, pk=pk)

    def get(self, request, pk):
        invoice = self.get_object(pk)
        serializer = PurchaseInvoiceSerializer(invoice)
        return Response(serializer.data)

    def delete(self, request, pk):
        invoice = self.get_object(pk)
        invoice.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

# ====== SALES INVOICE CRUD ======
class SalesInvoiceListAPIView(APIView):
    def get(self, request):
        invoices = SalesInvoice.objects.prefetch_related('items').all()
        serializer = SalesInvoiceSerializer(invoices, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = SalesInvoiceSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class SalesInvoiceDetailAPIView(APIView):
    def get_object(self, pk):
        return get_object_or_404(SalesInvoice, pk=pk)

    def get(self, request, pk):
        invoice = self.get_object(pk)
        serializer = SalesInvoiceSerializer(invoice)
        return Response(serializer.data)

    def delete(self, request, pk):
        invoice = self.get_object(pk)
        invoice.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

# ====== AI BILL UPLOAD ======
class BillUploadAPIView(APIView):
    def post(self, request):
        if 'image' not in request.FILES:
            return Response(
                {'error': 'No image provided. Please upload an image with key "image".'},
                status=status.HTTP_400_BAD_REQUEST
            )

        image_file = request.FILES['image']
        response_text = ""

        try:
            img = Image.open(image_file)

            # Configure Gemini
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key or api_key == 'your_gemini_api_key_here':
                return Response(
                    {'error': 'GEMINI_API_KEY not configured in .env'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.0-flash')

            prompt = """
            You are an expert accountant AI. Read the attached Indian Tax Invoice from Bengal Beverages.
            The invoice table has these EXACT columns in order:
            SI, Description of Goods, HSN Code, MRP/Bottle, NOB (Number of Bottles),
            Batch No, Mfg Date, UoM, Quantity, Rate, Amount, SPL Discount,
            Taxable Amount, CGST%, CGST Amount, SGST%, SGST Amount, Cess Amount, Total Amount

            Extract and return ONLY a valid raw JSON object (no markdown, no ```json fences).
            For any missing or unclear field, use 0.00 for decimals and "" for strings.
            ALL decimal values must be numbers, never null or empty string.
            Dates must be in YYYY-MM-DD format, or null if not found.

            {
              "supplier_name": "",
              "supplier_gstin": "",
              "invoice_no": "",
              "invoice_date": "YYYY-MM-DD",
              "e_way_bill_no": "",
              "vehicle_no": "",
              "place_of_supply": "",
              "total_taxable_amount": 0.00,
              "total_cgst_amount": 0.00,
              "total_sgst_amount": 0.00,
              "total_cess_amount": 0.00,
              "grand_total": 0.00,
              "items": [
                {
                  "description": "",
                  "hsn_code": "",
                  "batch_no": "",
                  "mfg_date": "YYYY-MM-DD",
                  "uom": "CASE",
                  "quantity": 0.00,
                  "rate": 0.00,
                  "amount": 0.00,
                  "discount_amount": 0.00,
                  "spl_discount_amount": 0.00,
                  "taxable_amount": 0.00,
                  "cgst_amount": 0.00,
                  "sgst_amount": 0.00,
                  "cess_amount": 0.00,
                  "total_item_amount": 0.00
                }
              ]
            }
            """

            response = model.generate_content([prompt, img])

            # Clean up potential markdown formatting from Gemini
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.startswith('```'):
                response_text = response_text[3:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]

            extracted_data = json.loads(response_text.strip())

            # --- Sanitize invoice-level decimal fields ---
            INVOICE_DECIMAL_FIELDS = [
                'total_taxable_amount', 'total_cgst_amount',
                'total_sgst_amount', 'total_cess_amount', 'grand_total'
            ]
            for field in INVOICE_DECIMAL_FIELDS:
                val = extracted_data.get(field)
                if val is None or val == '' or val == 'null':
                    extracted_data[field] = 0.00

            # --- Sanitize item-level decimal and date fields ---
            ITEM_DECIMAL_FIELDS = [
                'quantity', 'rate', 'amount', 'discount_amount', 'spl_discount_amount',
                'taxable_amount', 'cgst_amount', 'sgst_amount', 'cess_amount', 'total_item_amount'
            ]
            for item in extracted_data.get('items', []):
                for field in ITEM_DECIMAL_FIELDS:
                    val = item.get(field)
                    if val is None or val == '' or val == 'null':
                        item[field] = 0.00
                # Fix mfg_date if missing or placeholder
                mfg = item.get('mfg_date', '')
                if not mfg or mfg == 'YYYY-MM-DD':
                    item['mfg_date'] = None

            return Response(extracted_data, status=status.HTTP_200_OK)

        except json.JSONDecodeError:
            return Response(
                {'error': 'Failed to parse JSON from AI response.', 'raw_text': response_text},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )