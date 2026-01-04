# Softlink Pharmacy - Odoo 18 Module

## Overview
Softlink Pharmacy is a comprehensive pharmacy management module for Odoo 18 Community Edition, specifically designed for the Kenyan pharmaceutical market. It provides complete management of medicines, suppliers, sales transactions, and inventory tracking.

## Features

### Core Functionality
- **Medicine Management**: Track pharmaceutical products with detailed information
- **Supplier Management**: Manage pharmaceutical suppliers and their contact details
- **Sales Transactions**: Register medicine sales with automatic stock reduction
- **Inventory Tracking**: Monitor stock levels, expiry dates, and low stock alerts

### Key Features
1. **Medicine Product Model** (`medicine.product`)
   - Name, brand, and detailed description
   - Pricing in Kenyan Shillings (KES)
   - Stock quantity tracking
   - Expiry date monitoring with automatic calculations
   - Batch/lot number tracking
   - Manufacturing dates
   - Low stock alert levels
   - Total stock value calculations

2. **Supplier Model** (`medicine.supplier`)
   - Contact information with Kenyan phone format (+254xxx)
   - Email and website details
   - Physical address with city/region
   - Payment terms and lead time tracking
   - Statistics on supplied medicines and purchase values

3. **Sales Transaction Model** (`sale.transaction`)
   - Quick sale registration
   - Automatic stock reduction
   - Customer information tracking
   - Multiple payment methods (Cash, M-Pesa, Card, Credit)
   - Discount management
   - Sale status workflow (Draft → Completed → Cancelled)

4. **Sale Registration Wizard**
   - Quick interface for registering sales
   - Real-time stock availability checking
   - Automatic price lookup from medicine records
   - Discount calculation
   - One-click sale completion with automatic stock reduction

### Views
- **Tree Views**: Quick overview of all medicines and suppliers
- **Form Views**: Detailed information entry and editing
- **Search Filters**: Filter by name, brand, expiry date, stock status, and more
- **Grouping Options**: Group records by supplier, brand, city, payment method, etc.

### Security & Access Control
- **Admin Users**: Full access (Create, Read, Write, Delete) to all records
- **Regular Users**: Read-only access to medicines and suppliers
- **Sales Staff**: Can create and edit sales transactions but cannot delete
- Role-based access control using Odoo's built-in user groups

### Menu Structure
```
Softlink Pharmacy
├── Medicines
├── Suppliers
├── Sales
│   ├── Register Sale (Wizard)
│   └── Sales History
└── Inventory
    ├── Low Stock Medicines
    └── Medicines Expiring Soon
```

## Installation

1. Copy the `softlinkpharmacy` folder to your Odoo addons directory:
   ```
   /opt/odoo/odoo/addons/custom/softlinkpharmacy
   ```

2. In Odoo, go to **Apps** and click **Update Apps List**

3. Search for "Softlink Pharmacy" and click **Install**

## Dependencies
- base
- sale
- stock

## Module Files Structure
```
softlinkpharmacy/
├── __manifest__.py              # Module metadata
├── __init__.py                  # Package initialization
├── models/
│   ├── __init__.py
│   ├── medicine_product.py      # Medicine product model
│   ├── medicine_supplier.py     # Supplier model
│   └── sale_transaction.py      # Sales transaction model
├── views/
│   ├── medicine_product_views.xml   # Product views and actions
│   ├── medicine_supplier_views.xml  # Supplier views and actions
│   └── menu_views.xml               # Menus and sales views
├── wizards/
│   ├── __init__.py
│   ├── sale_wizard.py              # Sale registration wizard
│   └── sale_wizard_views.xml       # Wizard view
├── security/
│   ├── security.xml                # Record rules
│   └── ir_model_access.csv         # Model access control
└── data/
    ├── sequences.xml               # Number sequences
    └── demo_data.xml               # Demo data
```

## Usage Guide

### Adding a Medicine
1. Navigate to **Softlink Pharmacy → Medicines**
2. Click **Create**
3. Fill in:
   - Medicine name (required)
   - Brand name
   - Unit price in KES (required)
   - Quantity in stock
   - Expiry date
   - Supplier (optional)
   - Other details as needed
4. Click **Save**

### Adding a Supplier
1. Navigate to **Softlink Pharmacy → Suppliers**
2. Click **Create**
3. Fill in:
   - Supplier name (required)
   - Contact person
   - Phone (use format +254XXXXXXXXX)
   - Email
   - Address and city
   - Payment terms and lead time
4. Click **Save**

### Registering a Sale
**Method 1: Using the Wizard (Recommended)**
1. Navigate to **Softlink Pharmacy → Sales → Register Sale**
2. Select the medicine
3. Enter quantity sold
4. Enter customer details (optional)
5. Choose payment method
6. Add discount if applicable
7. Click **Complete Sale**
   - Stock is automatically reduced
   - Transaction is recorded

**Method 2: Manual Entry**
1. Navigate to **Softlink Pharmacy → Sales → Sales History**
2. Click **Create**
3. Fill in sale details
4. Click **Complete Sale** to finalize and reduce stock

### Monitoring Inventory
1. **Low Stock Alert**: Navigate to **Softlink Pharmacy → Inventory → Low Stock Medicines**
2. **Expiring Soon**: Navigate to **Softlink Pharmacy → Inventory → Medicines Expiring Soon**

## Features in Detail

### Automatic Calculations
- **Days Until Expiry**: Automatically calculated from expiry date
- **Is Expired**: Boolean flag indicating if medicine is expired
- **Low Stock Status**: Automatically shows if stock is below alert level
- **Total Stock Value**: Calculated as quantity × unit price in KES

### Stock Management
- Real-time stock quantity tracking
- Automatic stock reduction when sales are completed
- Stock restoration if sales are cancelled
- Low stock alert configuration per medicine
- Expiry date tracking with automatic calculations

### Payment Methods (Kenyan Market)
- Cash
- M-Pesa (Mobile money - popular in Kenya)
- Card/Bank transfers
- Credit accounts

### Discounts & Pricing
- Percentage-based discounts
- Automatic discount amount calculation
- Final amount shown after discount
- All prices in KES (Kenyan Shillings)

## API/Functions

### Medicine Product Model
- `action_view_sales()`: View all sales for a specific medicine
- `_compute_days_until_expiry()`: Calculate remaining days until expiry
- `_compute_is_expired()`: Check if medicine is expired
- `_compute_is_low_stock()`: Check if stock is below alert level
- `_compute_total_value()`: Calculate total stock value

### Supplier Model
- `action_view_medicines()`: View all medicines from a supplier
- `_compute_total_medicines()`: Count unique medicines supplied
- `_compute_total_purchase_value()`: Calculate total purchase value
- `_compute_rating()`: Get supplier rating

### Sale Transaction Model
- `action_complete_sale()`: Complete sale and reduce stock
- `action_cancel_sale()`: Cancel sale and restore stock
- `action_set_to_draft()`: Reset cancelled transaction to draft

### Sale Wizard
- `action_confirm_sale()`: Create transaction and reduce stock with validation

## Validation & Error Handling
- **Expired Medicine Alert**: Cannot sell expired medicines
- **Stock Validation**: Prevents overselling beyond available stock
- **Quantity Validation**: Ensures valid quantity entry
- **Sufficient Stock Check**: Warns before completing sale if stock insufficient

## Demo Data
The module includes demo data:
- **3 Sample Suppliers**: Kenya Pharmaceutical Distributors, East Africa Medical Supplies, City Pharmacy Wholesalers
- **7 Sample Medicines**: Including Paracetamol, Amoxicillin, Ibuprofen, Lisinopril, Metformin, Vitamin C
- **2 Sample Sales**: Completed transactions for reference

## Customization

### Adding Custom Fields
Edit the respective model files in `models/` and add new field definitions.

### Adding Reports
Create new view files in `views/` directory following Odoo XML structure.

### Modifying Access Control
Edit `security/ir_model_access.csv` to adjust user permissions.

## Support & Maintenance
- Module Version: 18.0.1.0.0
- For Odoo 18 Community Edition
- Designed for East African (Kenyan) market
- Uses KES currency convention
- Supports local phone number format (+254)

## License
See Odoo Community Edition license for details.

## Contact
Developed by: Softlink Solutions

---
**Last Updated**: January 2026
