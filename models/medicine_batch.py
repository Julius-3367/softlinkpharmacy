from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import date


class MedicineBatch(models.Model):
    _name = 'medicine.batch'
    _description = 'Medicine Batch/Lot Tracking'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'expiry_date, name'
    
    name = fields.Char(
        string='Batch/Lot Number',
        required=True,
        tracking=True,
        help='Unique batch or lot number from manufacturer'
    )
    
    medicine_id = fields.Many2one(
        comodel_name='medicine.product',
        string='Medicine',
        required=True,
        ondelete='cascade',
        tracking=True,
        help='The medicine this batch belongs to'
    )
    
    quantity = fields.Integer(
        string='Quantity',
        required=True,
        default=0,
        tracking=True,
        help='Current quantity available in this batch'
    )
    
    initial_quantity = fields.Integer(
        string='Initial Quantity',
        required=True,
        tracking=True,
        help='Original quantity received'
    )
    
    manufacturing_date = fields.Date(
        string='Manufacturing Date',
        tracking=True,
        help='Date when this batch was manufactured'
    )
    
    expiry_date = fields.Date(
        string='Expiry Date',
        required=True,
        tracking=True,
        help='Expiry date for this batch'
    )
    
    supplier_id = fields.Many2one(
        comodel_name='medicine.supplier',
        string='Supplier',
        tracking=True,
        help='Supplier who provided this batch'
    )
    
    received_date = fields.Date(
        string='Received Date',
        default=fields.Date.context_today,
        tracking=True,
        help='Date when batch was received'
    )
    
    cost_price = fields.Float(
        string='Cost Price (KES)',
        digits=(10, 2),
        tracking=True,
        help='Purchase cost per unit for this batch'
    )
    
    days_until_expiry = fields.Integer(
        string='Days Until Expiry',
        compute='_compute_days_until_expiry',
        store=True,
        help='Number of days until this batch expires'
    )
    
    is_expired = fields.Boolean(
        string='Is Expired',
        compute='_compute_is_expired',
        store=True,
        help='Indicates if this batch has expired'
    )
    
    is_near_expiry = fields.Boolean(
        string='Near Expiry',
        compute='_compute_is_near_expiry',
        store=True,
        help='Expires within 90 days'
    )
    
    state = fields.Selection(
        string='Status',
        selection=[
            ('active', 'Active'),
            ('near_expiry', 'Near Expiry'),
            ('expired', 'Expired'),
            ('depleted', 'Depleted'),
        ],
        compute='_compute_state',
        store=True,
        help='Current status of this batch'
    )
    
    active = fields.Boolean(
        string='Active',
        default=True,
        help='Enable/disable this batch'
    )
    
    notes = fields.Text(
        string='Notes',
        help='Additional notes about this batch'
    )
    
    @api.depends('expiry_date')
    def _compute_days_until_expiry(self):
        """Calculate days remaining until expiry"""
        for record in self:
            if record.expiry_date:
                today = date.today()
                delta = record.expiry_date - today
                record.days_until_expiry = delta.days
            else:
                record.days_until_expiry = 0
    
    @api.depends('expiry_date')
    def _compute_is_expired(self):
        """Check if batch is expired"""
        for record in self:
            if record.expiry_date:
                record.is_expired = record.expiry_date < date.today()
            else:
                record.is_expired = False
    
    @api.depends('days_until_expiry')
    def _compute_is_near_expiry(self):
        """Check if batch is near expiry (90 days)"""
        for record in self:
            record.is_near_expiry = 0 < record.days_until_expiry <= 90
    
    @api.depends('quantity', 'is_expired', 'is_near_expiry')
    def _compute_state(self):
        """Compute batch status"""
        for record in self:
            if record.quantity <= 0:
                record.state = 'depleted'
            elif record.is_expired:
                record.state = 'expired'
            elif record.is_near_expiry:
                record.state = 'near_expiry'
            else:
                record.state = 'active'
    
    @api.constrains('quantity', 'initial_quantity')
    def _check_quantity(self):
        """Validate quantities"""
        for record in self:
            if record.initial_quantity < 0:
                raise ValidationError('Initial quantity cannot be negative!')
            if record.quantity < 0:
                raise ValidationError('Quantity cannot be negative!')
            if record.quantity > record.initial_quantity:
                raise ValidationError('Current quantity cannot exceed initial quantity!')
    
    @api.constrains('expiry_date', 'manufacturing_date')
    def _check_dates(self):
        """Validate dates"""
        for record in self:
            if record.manufacturing_date and record.expiry_date:
                if record.expiry_date <= record.manufacturing_date:
                    raise ValidationError('Expiry date must be after manufacturing date!')
    
    def name_get(self):
        """Custom display name"""
        result = []
        for record in self:
            name = f"{record.name} ({record.medicine_id.name}) - Expires: {record.expiry_date}"
            result.append((record.id, name))
        return result
