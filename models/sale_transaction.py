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
    
    # Tax Fields (16% VAT for Kenya)
    vat_rate = fields.Float(
        string='VAT Rate %',
        default=16.0,
        digits=(5, 2),
        help='Value Added Tax rate (Kenya: 16%)'
    )
    
    vat_amount = fields.Float(
        string='VAT Amount (KES)',
        compute='_compute_vat_amount',
        store=True,
        digits=(12, 2),
        help='Calculated VAT amount'
    )
    
    amount_before_vat = fields.Float(
        string='Amount Before VAT (KES)',
        compute='_compute_amount_before_vat',
        store=True,
        digits=(12, 2),
        help='Amount excluding VAT'
    )
    
    final_amount = fields.Float(
        string='Final Amount (KES)',
        compute='_compute_final_amount',
        store=True,
        digits=(12, 2),
        help='Final amount after discount and VAT'
    )
    
    # Prescription & Approval Fields
    prescription_id = fields.Many2one(
        comodel_name='medicine.prescription',
        string='Prescription',
        help='Linked prescription for prescription-only medicines'
    )
    
    batch_id = fields.Many2one(
        comodel_name='medicine.batch',
        string='Batch/Lot',
        help='Batch from which medicine was dispensed'
    )
    
    pharmacist_id = fields.Many2one(
        comodel_name='res.users',
        string='Verified By Pharmacist',
        help='Pharmacist who verified the sale'
    )
    
    requires_approval = fields.Boolean(
        string='Requires Pharmacist Approval',
        compute='_compute_requires_approval',
        store=False,
        help='Based on whether medicine requires prescription'
    )
    
    state = fields.Selection(
        string='Status',
        selection=[
            ('draft', 'Draft'),
            ('pending_approval', 'Pending Approval'),
            ('approved', 'Approved'),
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
    def _compute_amount_before_vat(self):
        """Calculate amount before VAT (after discount)"""
        for record in self:
            record.amount_before_vat = record.total_amount - record.discount_amount
    
    @api.depends('amount_before_vat', 'vat_rate')
    def _compute_vat_amount(self):
        """Calculate VAT amount"""
        for record in self:
            record.vat_amount = (record.amount_before_vat * record.vat_rate) / 100
    
    @api.depends('amount_before_vat', 'vat_amount')
    def _compute_final_amount(self):
        """Calculate final amount (after discount + VAT)"""
        for record in self:
            record.final_amount = record.amount_before_vat + record.vat_amount
    
    @api.depends('medicine_id')
    def _compute_requires_approval(self):
        """Check if medicine requires pharmacist approval"""
        for record in self:
            record.requires_approval = (
                record.medicine_id.requires_prescription or
                record.medicine_id.is_controlled_substance
            )
    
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
            # Check if requires approval but not approved yet
            if record.requires_approval and record.state not in ['approved', 'completed']:
                raise UserError(
                    'This medicine requires pharmacist approval before dispensing! '
                    'Please get approval first.'
                )
            
            if record.state in ['draft', 'approved']:
                # Check prescription requirement
                if record.medicine_id.requires_prescription and not record.prescription_id:
                    raise UserError(
                        f'{record.medicine_id.name} requires a prescription! '
                        'Please attach a valid prescription.'
                    )
                
                # Check if sufficient stock
                if record.medicine_id.quantity_in_stock < record.quantity_sold:
                    raise UserError(
                        f'Insufficient stock! Available: {record.medicine_id.quantity_in_stock}, '
                        f'Requested: {record.quantity_sold}'
                    )
                
                # Update batch quantity if batch selected
                if record.batch_id:
                    if record.batch_id.quantity < record.quantity_sold:
                        raise UserError(
                            f'Insufficient quantity in batch {record.batch_id.name}! '
                            f'Available: {record.batch_id.quantity}, Requested: {record.quantity_sold}'
                        )
                    record.batch_id.quantity -= record.quantity_sold
                
                # Reduce stock
                record.medicine_id.quantity_in_stock -= record.quantity_sold
                
                # Link prescription as dispensed
                if record.prescription_id:
                    record.prescription_id.action_dispense()
                    record.prescription_id.sale_transaction_id = record.id
                
                # Mark as completed
                record.state = 'completed'
    
    def action_request_approval(self):
        """Request pharmacist approval"""
        for record in self:
            if record.state == 'draft':
                record.state = 'pending_approval'
    
    def action_approve(self):
        """Approve sale (pharmacist action)"""
        for record in self:
            if record.state == 'pending_approval':
                record.pharmacist_id = self.env.user
                record.state = 'approved'
    
    def action_reject(self):
        """Reject sale approval"""
        for record in self:
            if record.state == 'pending_approval':
                record.state = 'draft'
    
    def action_cancel_sale(self):
        """Cancel the sale"""
        for record in self:
            if record.state == 'completed':
                # Restore stock if transaction was completed
                record.medicine_id.quantity_in_stock += record.quantity_sold
                
                # Restore batch quantity
                if record.batch_id:
                    record.batch_id.quantity += record.quantity_sold
            
            record.state = 'cancelled'
    
    def action_set_to_draft(self):
        """Reset to draft state"""
        for record in self:
            if record.state in ['cancelled', 'pending_approval']:
                record.state = 'draft'
                record.pharmacist_id = False
