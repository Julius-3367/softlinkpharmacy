{
    'name': 'Softlink Pharmacy',
    'version': '18.0.1.0.0',
    'category': 'Pharmacy',
    'summary': 'Medicine and Supplier Management for Kenyan Pharmacies',
    'description': '''
        Softlink Pharmacy Module
        
        This module provides comprehensive management of:
        - Medicines and pharmaceutical products
        - Suppliers and sourcing
        - Sales transactions with automatic stock reduction
        - Inventory tracking with expiry date management
        
        Designed for the Kenyan pharmaceutical market with KES currency
        and local conventions.
    ''',
    'author': 'Softlink Solutions',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
    ],
    'data': [
        # Security
        'security/ir.model.access.csv',
        
        # Data
        'data/sequences.xml',
        
        # Views
        'views/medicine_product_views.xml',
        'views/medicine_supplier_views.xml',
        
        # Wizards (before menus that reference them)
        'wizards/sale_wizard_views.xml',
        
        # Reports
        'report/sale_receipt_report.xml',
        
        # Menus (after all views and wizards)
        'views/menu_views.xml',
    ],
    'demo': [
        'data/demo_data.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
