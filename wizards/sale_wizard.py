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
    
    vat_rate = fields.Float(
        string='VAT Rate %',
        default=16.0,
        digits=(5, 2),
        help='Value Added Tax rate (Kenya: 16%)'
    )
    
    prescription_id = fields.Many2one(
        comodel_name='medicine.prescription',
        string='Prescription',
        help='Attach prescription if medicine requires it'
    )
    
    batch_id = fields.Many2one(
        comodel_name='medicine.batch',
        string='Batch/Lot',
        domain="[('medicine_id', '=', medicine_id), ('quantity', '>', 0), ('state', '=', 'active')]",
        help='Select batch to dispense from (FEFO recommended)'
    )
    
    requires_prescription = fields.Boolean(
        string='Requires Prescription',
        related='medicine_id.requires_prescription',
        help='Medicine requires prescription'
    )
    
    requires_approval = fields.Boolean(
        string='Requires Pharmacist Approval',
        compute='_compute_requires_approval',
        help='Medicine requires pharmacist approval'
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
    
    amount_before_vat = fields.Float(
        string='Amount Before VAT (KES)',
        compute='_compute_amount_before_vat',
        store=False,
        help='Amount after discount, before VAT'
    )
    
    vat_amount = fields.Float(
        string='VAT Amount (KES)',
        compute='_compute_vat_amount',
        store=False,
        help='Calculated VAT amount'
    )
    
    final_amount = fields.Float(
        string='Final Amount (KES)',
        compute='_compute_final_amount',
        store=False,
        help='Total after discount and VAT'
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
    def _compute_amount_before_vat(self):
        """Calculate amount before VAT (after discount)"""
        for record in self:
            discount = (record.total_amount * record.discount_percent) / 100
            record.amount_before_vat = record.total_amount - discount
    
    @api.depends('amount_before_vat', 'vat_rate')
    def _compute_vat_amount(self):
        """Calculate VAT amount"""
        for record in self:
            record.vat_amount = (record.amount_before_vat * record.vat_rate) / 100
    
    @api.depends('amount_before_vat', 'vat_amount')
    def _compute_final_amount(self):
        """Calculate final amount after discount and VAT"""
        for record in self:
            record.final_amount = record.amount_before_vat + record.vat_amount
    
    @api.depends('medicine_id')
    def _compute_requires_approval(self):
        """Check if requires pharmacist approval"""
        for record in self:
            if record.medicine_id:
                record.requires_approval = (
                    record.medicine_id.requires_prescription or
                    record.medicine_id.is_controlled_substance
                )
            else:
                record.requires_approval = False
    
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
        """Create sale transaction"""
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
        
        # Check prescription requirement
        if self.medicine_id.requires_prescription and not self.prescription_id:
            raise ValidationError(
                f'{self.medicine_id.name} requires a prescription! Please attach one.'
            )
        
        # Check batch if selected
        if self.batch_id:
            if self.batch_id.quantity < self.quantity_sold:
                raise ValidationError(
                    f'Insufficient quantity in batch {self.batch_id.name}! '
                    f'Available: {self.batch_id.quantity}'
                )
            if self.batch_id.is_expired:
                raise ValidationError(
                    f'Cannot dispense from expired batch! Expiry: {self.batch_id.expiry_date}'
                )
        
        # Check if medicine is expired (if no batch tracking)
        if not self.batch_id:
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
            'vat_rate': self.vat_rate,
            'prescription_id': self.prescription_id.id if self.prescription_id else False,
            'batch_id': self.batch_id.id if self.batch_id else False,
            'notes': self.notes,
        })
        
        # If requires approval, set to pending
        if self.requires_approval:
            sale_transaction.action_request_approval()
            message = 'Sale created and sent for pharmacist approval.'
        else:
            # Automatically complete the sale
            sale_transaction.action_complete_sale()
            message = 'Sale completed successfully!'
        
        # Return action to view the created transaction
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'sale.transaction',
            'view_mode': 'form',
            'res_id': sale_transaction.id,
            'target': 'current',
            'context': {'message': message},
        }
