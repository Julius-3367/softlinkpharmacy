from odoo import models, fields, api
from odoo.exceptions import ValidationError


class SaleWizard(models.TransientModel):
    _name = 'sale.wizard'
    _description = 'Quick Sale Registration Wizard'
    
    medicine_id = fields.Many2one(
        comodel_name='medicine.product',
        string='Medicine',
        required=True,
        help='Select the medicine being sold'
    )
    
    quantity_sold = fields.Integer(
        string='Quantity',
        required=True,
        default=1,
        help='Number of units sold'
    )
    
    customer_name = fields.Char(
        string='Customer Name',
        help='Name of the customer'
    )
    
    customer_phone = fields.Char(
        string='Customer Phone',
        help='Customer contact number'
    )
    
    payment_method = fields.Selection(
        string='Payment Method',
        selection=[
            ('cash', 'Cash'),
            ('mpesa', 'M-Pesa'),
            ('card', 'Card/Bank'),
            ('credit', 'Credit Account'),
        ],
        default='cash',
        required=True,
        help='How customer paid'
    )
    
    discount_percent = fields.Float(
        string='Discount %',
        default=0,
        digits=(5, 2),
        help='Discount percentage to apply'
    )
    
    notes = fields.Text(
        string='Notes',
        help='Additional notes about this sale'
    )
    
    unit_price = fields.Float(
        string='Unit Price (KES)',
        compute='_compute_unit_price',
        store=False,
        help='Current medicine unit price'
    )
    
    total_amount = fields.Float(
        string='Total Amount (KES)',
        compute='_compute_total_amount',
        store=False,
        help='Total before discount'
    )
    
    final_amount = fields.Float(
        string='Final Amount (KES)',
        compute='_compute_final_amount',
        store=False,
        help='Total after discount'
    )
    
    available_stock = fields.Integer(
        string='Available Stock',
        compute='_compute_available_stock',
        store=False,
        help='Current available stock'
    )
    
    @api.depends('medicine_id')
    def _compute_unit_price(self):
        """Get unit price from selected medicine"""
        for record in self:
            if record.medicine_id:
                record.unit_price = record.medicine_id.price
            else:
                record.unit_price = 0
    
    @api.depends('medicine_id', 'quantity_sold', 'unit_price')
    def _compute_total_amount(self):
        """Calculate total before discount"""
        for record in self:
            record.total_amount = record.quantity_sold * record.unit_price
    
    @api.depends('total_amount', 'discount_percent')
    def _compute_final_amount(self):
        """Calculate final amount after discount"""
        for record in self:
            discount = (record.total_amount * record.discount_percent) / 100
            record.final_amount = record.total_amount - discount
    
    @api.depends('medicine_id')
    def _compute_available_stock(self):
        """Show available stock for selected medicine"""
        for record in self:
            if record.medicine_id:
                record.available_stock = record.medicine_id.quantity_in_stock
            else:
                record.available_stock = 0
    
    @api.onchange('medicine_id')
    def _onchange_medicine(self):
        """Reset quantity when medicine changes"""
        if self.medicine_id:
            self.quantity_sold = 1
    
    def action_confirm_sale(self):
        """Create sale transaction and reduce stock"""
        self.ensure_one()
        
        # Validation
        if not self.medicine_id:
            raise ValidationError('Please select a medicine')
        
        if self.quantity_sold <= 0:
            raise ValidationError('Quantity must be greater than 0')
        
        if self.quantity_sold > self.medicine_id.quantity_in_stock:
            raise ValidationError(
                f'Insufficient stock! Available: {self.medicine_id.quantity_in_stock}, '
                f'Requested: {self.quantity_sold}'
            )
        
        # Check if medicine is expired
        from datetime import date
        if self.medicine_id.expiry_date and self.medicine_id.expiry_date < date.today():
            raise ValidationError(
                f'Cannot sell expired medicine! Expiry date: {self.medicine_id.expiry_date}'
            )
        
        # Create sale transaction
        sale_transaction = self.env['sale.transaction'].create({
            'medicine_id': self.medicine_id.id,
            'quantity_sold': self.quantity_sold,
            'unit_price': self.medicine_id.price,
            'customer_name': self.customer_name,
            'customer_phone': self.customer_phone,
            'payment_method': self.payment_method,
            'discount_percent': self.discount_percent,
            'notes': self.notes,
        })
        
        # Automatically complete the sale and reduce stock
        sale_transaction.action_complete_sale()
        
        # Return action to view the created transaction
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'sale.transaction',
            'view_mode': 'form',
            'res_id': sale_transaction.id,
            'target': 'current',
            'context': {'readonly': True},
        }
