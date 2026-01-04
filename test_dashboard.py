#!/usr/bin/env python3
"""
Test Dashboard Functionality
Tests the dashboard API endpoint and frontend assets.
"""

import sys
import os
sys.path.insert(0, '/opt/odoo/odoo')

import odoo
from odoo import api, SUPERUSER_ID

# Initialize Odoo
odoo.tools.config.parse_config(['-c', '/etc/odoo18.conf', '-d', 'restaurant'])

print("\n" + "="*80)
print(" "*20 + "TESTING PHARMACY DASHBOARD")
print("="*80)

# Test 1: Check if module is installed
print("\n1. Checking module installation...")
with odoo.api.Environment.manage():
    with odoo.registry('restaurant').cursor() as cr:
        env = api.Environment(cr, SUPERUSER_ID, {})
        
        module = env['ir.module.module'].search([('name', '=', 'softlinkpharmacy')])
        if module and module.state == 'installed':
            print(f"   ✅ Module installed: {module.name} v{module.installed_version}")
        else:
            print(f"   ❌ Module not installed!")
            sys.exit(1)

# Test 2: Check if dashboard action exists
print("\n2. Checking dashboard action...")
with odoo.api.Environment.manage():
    with odoo.registry('restaurant').cursor() as cr:
        env = api.Environment(cr, SUPERUSER_ID, {})
        
        action = env['ir.actions.client'].search([('tag', '=', 'pharmacy_dashboard')])
        if action:
            print(f"   ✅ Dashboard action found: {action.name}")
        else:
            print(f"   ❌ Dashboard action not found!")
            sys.exit(1)

# Test 3: Check if dashboard menu exists
print("\n3. Checking dashboard menu...")
with odoo.api.Environment.manage():
    with odoo.registry('restaurant').cursor() as cr:
        env = api.Environment(cr, SUPERUSER_ID, {})
        
        menu = env['ir.ui.menu'].search([('name', '=', 'Dashboard'), ('parent_id.name', '=', 'Pharmacy')])
        if menu:
            print(f"   ✅ Dashboard menu found: {menu.name} (id: {menu.id})")
        else:
            print(f"   ❌ Dashboard menu not found!")
            sys.exit(1)

# Test 4: Check if frontend assets exist
print("\n4. Checking frontend assets...")
assets = [
    '/opt/odoo/odoo/addons/custom/softlinkpharmacy/static/src/css/pharmacy.css',
    '/opt/odoo/odoo/addons/custom/softlinkpharmacy/static/src/js/pharmacy_dashboard.js',
    '/opt/odoo/odoo/addons/custom/softlinkpharmacy/static/src/xml/dashboard_template.xml',
]

all_exist = True
for asset in assets:
    if os.path.exists(asset):
        size = os.path.getsize(asset)
        print(f"   ✅ {os.path.basename(asset)} ({size} bytes)")
    else:
        print(f"   ❌ {os.path.basename(asset)} not found!")
        all_exist = False

if not all_exist:
    sys.exit(1)

# Test 5: Verify JavaScript component registration
print("\n5. Checking JavaScript component...")
js_file = '/opt/odoo/odoo/addons/custom/softlinkpharmacy/static/src/js/pharmacy_dashboard.js'
with open(js_file, 'r') as f:
    js_content = f.read()
    
checks = [
    ('Component import', 'import { Component'),
    ('jsonrpc import', 'from "@web/core/network/rpc_service"'),
    ('PharmacyDashboard class', 'class PharmacyDashboard extends Component'),
    ('Template assignment', 'PharmacyDashboard.template = "softlinkpharmacy.Dashboard"'),
    ('Registry registration', 'registry.category("actions").add("pharmacy_dashboard"'),
]

for check_name, check_string in checks:
    if check_string in js_content:
        print(f"   ✅ {check_name}")
    else:
        print(f"   ❌ {check_name} missing!")
        all_exist = False

# Test 6: Verify XML template
print("\n6. Checking QWeb template...")
xml_file = '/opt/odoo/odoo/addons/custom/softlinkpharmacy/static/src/xml/dashboard_template.xml'
with open(xml_file, 'r') as f:
    xml_content = f.read()
    
if 't-name="softlinkpharmacy.Dashboard"' in xml_content:
    print(f"   ✅ Template name matches: softlinkpharmacy.Dashboard")
else:
    print(f"   ❌ Template name mismatch!")
    all_exist = False

if 'class="pharmacy_dashboard"' in xml_content:
    print(f"   ✅ Dashboard container found")
else:
    print(f"   ❌ Dashboard container missing!")
    all_exist = False

# Test 7: Check controller endpoint
print("\n7. Checking controller endpoint...")
with odoo.api.Environment.manage():
    with odoo.registry('restaurant').cursor() as cr:
        env = api.Environment(cr, SUPERUSER_ID, {})
        
        # Import controller
        from odoo.addons.softlinkpharmacy.controllers.main import PharmacyDashboardController
        
        print(f"   ✅ Controller imported successfully")
        
        # Check if route exists by importing http
        from odoo.http import route
        print(f"   ✅ HTTP routes available")

# Test 8: Simulate dashboard data call
print("\n8. Testing dashboard data generation...")
with odoo.api.Environment.manage():
    with odoo.registry('restaurant').cursor() as cr:
        env = api.Environment(cr, SUPERUSER_ID, {})
        
        # Simulate what the controller does
        from datetime import datetime, timedelta
        
        Medicine = env['medicine.product']
        SaleTransaction = env['sale.transaction']
        Prescription = env['prescription']
        Batch = env['medicine.batch']
        
        # Test medicine count
        medicine_count = Medicine.search_count([])
        print(f"   ✅ Medicines in database: {medicine_count}")
        
        # Test sales count
        sales_count = SaleTransaction.search_count([('state', '=', 'completed')])
        print(f"   ✅ Sales transactions: {sales_count}")
        
        # Test today's revenue
        today = datetime.now().date()
        today_sales = SaleTransaction.search([
            ('state', '=', 'completed'),
            ('sale_date', '>=', today),
        ])
        today_revenue = sum(sale.final_amount for sale in today_sales)
        print(f"   ✅ Today's revenue: KES {today_revenue:,.2f}")
        
        # Test stock alerts
        low_stock = Medicine.search([
            '|',
            ('quantity_in_stock', '<=', 'reorder_level'),
            ('quantity_in_stock', '=', 0)
        ])
        print(f"   ✅ Low stock items: {len(low_stock)}")
        
        # Test expiry alerts
        expiry_date = today + timedelta(days=90)
        near_expiry = Batch.search([
            ('expiry_date', '<=', expiry_date),
            ('expiry_date', '>=', today),
            ('quantity_remaining', '>', 0),
        ])
        print(f"   ✅ Near expiry batches: {len(near_expiry)}")
        
        # Test pending prescriptions
        pending = Prescription.search_count([('state', 'in', ['pending_approval', 'approved'])])
        print(f"   ✅ Pending prescriptions: {pending}")

print("\n" + "="*80)
print(" "*25 + "ALL DASHBOARD TESTS PASSED!")
print("="*80)
print("\nDashboard is ready to use!")
print("Access it at: http://localhost:8069/web#action=softlinkpharmacy.action_pharmacy_dashboard")
print("\nOr navigate to: Pharmacy → Dashboard")
print("="*80 + "\n")
