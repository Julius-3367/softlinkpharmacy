# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from datetime import datetime, timedelta
import json

class PharmacyDashboard(http.Controller):
    
    @http.route('/pharmacy/dashboard/data', type='json', auth='user')
    def get_dashboard_data(self):
        """Get dashboard statistics and charts data"""
        
        # Get models
        Medicine = request.env['medicine.product']
        SaleTransaction = request.env['sale.transaction']
        Batch = request.env['medicine.batch']
        Prescription = request.env['medicine.prescription']
        
        # Date ranges
        today = datetime.now().date()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)
        
        # Sales statistics
        today_sales = SaleTransaction.search([
            ('sale_date', '=', today),
            ('state', '=', 'completed')
        ])
        
        week_sales = SaleTransaction.search([
            ('sale_date', '>=', week_ago),
            ('state', '=', 'completed')
        ])
        
        month_sales = SaleTransaction.search([
            ('sale_date', '>=', month_ago),
            ('state', '=', 'completed')
        ])
        
        # Revenue calculations
        today_revenue = sum(sale.final_amount for sale in today_sales)
        week_revenue = sum(sale.final_amount for sale in week_sales)
        month_revenue = sum(sale.final_amount for sale in month_sales)
        
        # Stock alerts
        # Find medicines where stock is at or below reorder level
        all_medicines = Medicine.search([])
        low_stock = all_medicines.filtered(
            lambda m: m.quantity_in_stock > 0 and m.quantity_in_stock <= m.reorder_level
        )
        
        out_of_stock = Medicine.search([('quantity_in_stock', '=', 0)])
        
        # Batch alerts
        near_expiry = Batch.search([('is_near_expiry', '=', True)])
        expired = Batch.search([('is_expired', '=', True)])
        
        # Prescription stats
        pending_prescriptions = Prescription.search([('state', 'in', ['new', 'verified'])])
        pending_approvals = SaleTransaction.search([('state', '=', 'pending_approval')])
        
        # Top selling medicines (last 30 days)
        sales_by_medicine = {}
        for sale in month_sales:
            med_name = sale.medicine_id.name
            if med_name not in sales_by_medicine:
                sales_by_medicine[med_name] = {
                    'name': med_name,
                    'quantity': 0,
                    'revenue': 0
                }
            sales_by_medicine[med_name]['quantity'] += sale.quantity_sold
            sales_by_medicine[med_name]['revenue'] += sale.final_amount
        
        top_sellers = sorted(sales_by_medicine.values(), key=lambda x: x['revenue'], reverse=True)[:5]
        
        # Daily sales trend (last 7 days)
        daily_sales = []
        for i in range(7):
            date = today - timedelta(days=i)
            day_sales = SaleTransaction.search([
                ('sale_date', '=', date),
                ('state', '=', 'completed')
            ])
            daily_sales.insert(0, {
                'date': date.strftime('%a %d'),
                'revenue': sum(sale.final_amount for sale in day_sales),
                'count': len(day_sales)
            })
        
        return {
            'stats': {
                'today_revenue': today_revenue,
                'today_sales': len(today_sales),
                'week_revenue': week_revenue,
                'month_revenue': month_revenue,
                'low_stock': len(low_stock),
                'out_of_stock': len(out_of_stock),
                'near_expiry': len(near_expiry),
                'expired': len(expired),
                'pending_prescriptions': len(pending_prescriptions),
                'pending_approvals': len(pending_approvals),
            },
            'top_sellers': top_sellers,
            'daily_sales': daily_sales,
            'alerts': {
                'low_stock': [{'id': m.id, 'name': m.name, 'stock': m.quantity_in_stock} for m in low_stock[:5]],
                'near_expiry': [{'id': b.id, 'name': b.name, 'medicine': b.medicine_id.name, 'days': b.days_until_expiry} for b in near_expiry[:5]],
            }
        }
    
    @http.route('/pharmacy/medicine/search', type='json', auth='user')
    def search_medicine(self, query='', limit=10):
        """Quick search for medicines"""
        Medicine = request.env['medicine.product']
        
        domain = []
        if query:
            domain = [
                '|', '|', '|',
                ('name', 'ilike', query),
                ('generic_name', 'ilike', query),
                ('barcode', 'ilike', query),
                ('active_ingredient', 'ilike', query)
            ]
        
        medicines = Medicine.search(domain, limit=limit)
        
        return [{
            'id': m.id,
            'name': m.name,
            'generic_name': m.generic_name or '',
            'price': m.price,
            'stock': m.quantity_in_stock,
            'barcode': m.barcode or '',
            'requires_prescription': m.requires_prescription,
        } for m in medicines]
