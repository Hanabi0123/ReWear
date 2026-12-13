# ReWear — Django Marketplace

A multi-vendor marketplace for pre-owned clothing, shoes, and accessories.

## Requirements
- Python 3.10+
- pip

## Setup (Windows PowerShell)
```powershell
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations marketplace
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/

## Setup (macOS/Linux)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations marketplace
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Main features
- Custom user model with buyer/seller roles
- Registration, login, logout and profile editing
- Public catalog with search, category, size, condition and price filters
- Seller product CRUD, multiple product photos and stock/status management
- Cart, address management, validated demo checkout and order history
- Seller order fulfillment status updates
- Favorites, purchase-eligible reviews and listing reports
- Django admin for platform management

## Demo payment
Checkout uses a clearly labeled **cash on delivery / demo payment** workflow. No real payment is collected or claimed. Configure a payment gateway and verified server-side webhooks before accepting online payments.

## Important
The custom user model is configured before the first migration. Do not run `migrate` before `makemigrations marketplace` on a fresh database.
