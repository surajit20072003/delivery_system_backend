# delivery_system_backend

A Django REST Framework backend for managing delivery operations including:
- Stock & Inventory Management
- Purchase & Sales Invoicing (GST Compliant)
- Employee & Attendance Tracking
- Customer Management

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # Add your environment variables
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Environment Variables

Create a `.env` file with:
```
SECRET_KEY=your_secret_key
DEBUG=True
```

## Admin Panel
Access at: `http://127.0.0.1:8000/admin/`
