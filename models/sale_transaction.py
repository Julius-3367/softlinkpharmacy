from odoo import models, fields, api
from odoo.exceptions import UserError


class SaleTransaction(models.Model):
    _name = 'sale.transaction'
    _description = 'Medicine Sale Transaction'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'sale_date desc, id desc'
    
    name = fields.Char(
        string='Transaction Number',
        readonly=True,
        copy=False,
        default=lambda self: 'New'
    )
    
    medicine_id = fields.Many2one(
        comodel_name='medicine.product',
        string='Medicine',
        required=True,
        tracking=True,
        ondelete='restrict',
        help='The medicine being sold'
    )
    
    quantity_sold = fields.Integer(
        string='Quantity Sold',
        required=True,
        default=1,
        tracking=True,
        help='Number of units sold'
    )
    
    unit_price = fields.Float(
        string='Unit Price (KES)',
        required=True,
        digits=(10, 2),
        help='Selling price per unit in KES'
    )
    
    total_amount = fields.Float(
        string='Total Amount (KES)',
        compute='_compute_total_amount',
        store=True,
        digits=(12, 2),
        help='Total sale amount in KES'
    )
    
    sale_date = fields.Datetime(
        string='Sale Date',
        required=True,
        default=fields.Datetime.now,
        tracking=True,
        help='Date and time of sale'
    )
    
    customer_name = fields.Char(
        string='Customer Name',
        tracking=True,
        help='Name of customer making the purchase'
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
        tracking=True,
        help='How customer paid'
    )
    
    notes = fields.Text(
        string='Notes',
        help='Additional notes about the transaction'
    )
    
    discount_percent = fields.Float(
        string='Discount %',
        default=0,
        digits=(5, 2),
        help='Discount percentage applied'
    )
    
    discount_amount = fields.Float(
        string='Discount Amount (KES)',
        compute='_compute_discount_amount',
        store=False,
        digits=(12, 2),
        help='Calculated discount amount'
    )
    
    final_amount = fields.Float(
        string='Final Amount (KES)',
        compute='_compute_final_amount',
        store=False,
        digits=(12, 2),
        help='Final amount after discount'
    )
    
    state = fields.Selection(
        string='Status',
        selection=[
            ('draft', 'Draft'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
        ],
        default='draft',
        tracking=True,
        help='Transaction status'
    )
    
    @api.depends('quantity_sold', 'unit_price')
    def _compute_total_amount(self):
        """Calculate total amount before discount"""
        for record in self:
            record.total_amount = record.quantity_sold * record.unit_price
    
    @api.depends('total_amount', 'discount_percent')
    def _compute_discount_amount(self):
        """Calculate discount amount"""
        for record in self:
            record.discount_amount = (record.total_amount * record.discount_percent) / 100
    
    @api.depends('total_amount', 'discount_amount')
    def _compute_final_amount(self):
        """Calculate final amount after discount"""
        for record in self:
            record.final_amount = record.total_amount - record.discount_amount
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to generate sequence number"""
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('sale.transaction') or 'New'
        return super().create(vals_list)
    
    def action_complete_sale(self):
        """Complete sale and reduce stock"""
        for record in self:
            if record.state == 'draft':
                # Check if sufficient stock
                if record.medicine_id.quantity_in_stock < record.quantity_sold:
                    raise UserError(
                        f'Insufficient stock! Available: {record.medicine_id.quantity_in_stock}, '
                        f'Requested: {record.quantity_sold}'
                    )
                
                # Reduce stock
                record.medicine_id.quantity_in_stock -= record.quantity_sold
                
                # Mark as completed
                record.state = 'completed'
    
    def action_cancel_sale(self):
        """Cancel the sale"""
        for record in self:
            if record.state == 'completed':
                # Restore stock if transaction was completed
                record.medicine_id.quantity_in_stock += record.quantity_sold
            
            record.state = 'cancelled'
    
    def action_set_to_draft(self):
        """Reset to draft state"""
        for record in self:
            if record.state == 'cancelled':
                record.state = 'draft'
