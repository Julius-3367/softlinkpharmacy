{
    'name': 'Softlink Pharmacy',
    'version': '18.0.2.0.0',
    'category': 'Pharmacy',
    'summary': 'Comprehensive Pharmacy Management with Batch Tracking & Prescriptions',
    'description': '''
        Softlink Pharmacy Module - Professional Edition
        
        This module provides comprehensive pharmacy management with:
        - Medicine management with batch/lot tracking (FEFO)
        - Prescription management with doctor & patient details
        - Pharmacist approval workflow for controlled substances
        - Tax calculation (16% VAT for Kenya)
        - Barcode/SKU support for scanning
        - Stock alerts and reorder levels
        - Regulatory compliance (PPB registration, storage conditions)
        - Professional receipt generation with VAT breakdown
        
        Designed for Kenyan pharmacies complying with Pharmacy and Poisons Board (PPB)
        regulations and international pharmaceutical standards.
    ''',
    'author': 'Softlink Solutions',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
        'web',
    ],
    'data': [
        # Security
        'security/ir.model.access.csv',
        
        # Data
        'data/sequences.xml',
        
        # Views
        'views/medicine_product_views.xml',
        'views/medicine_supplier_views.xml',
        'views/medicine_batch_views.xml',
        'views/prescription_views.xml',
        
        # Wizards (before menus that reference them)
        'wizards/sale_wizard_views.xml',
        
        # Reports
        'report/sale_receipt_report.xml',
        
        # Dashboard
        'views/dashboard_views.xml',
        
        # Menus (after all views and wizards)
        'views/menu_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'softlinkpharmacy/static/src/css/pharmacy.css',
            'softlinkpharmacy/static/src/js/pharmacy_dashboard.js',
            'softlinkpharmacy/static/src/xml/dashboard_template.xml',
        ],
    },
    'demo': [
        'data/demo_data.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
