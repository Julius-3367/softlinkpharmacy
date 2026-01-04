from odoo import models, fields, api


class MedicineProduct(models.Model):
    _name = 'medicine.product'
    _description = 'Pharmaceutical Medicine Product'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'
    
    name = fields.Char(
        string='Medicine Name',
        required=True,
        tracking=True,
        help='The official name of the medicine'
    )
    
    brand = fields.Char(
        string='Brand Name',
        tracking=True,
        help='Manufacturer or brand name'
    )
    
    generic_name = fields.Char(
        string='Generic Name',
        tracking=True,
        help='Generic/scientific name of the medicine'
    )
    
    barcode = fields.Char(
        string='Barcode/SKU',
        tracking=True,
        help='Barcode or Stock Keeping Unit for scanning'
    )
    
    active_ingredient = fields.Char(
        string='Active Ingredient',
        tracking=True,
        help='Main active pharmaceutical ingredient'
    )
    
    strength = fields.Char(
        string='Strength/Dosage',
        tracking=True,
        help='Strength or dosage (e.g., 500mg, 250mg/5ml)'
    )
    
    dosage_form = fields.Selection(
        string='Dosage Form',
        selection=[
            ('tablet', 'Tablet'),
            ('capsule', 'Capsule'),
            ('syrup', 'Syrup/Suspension'),
            ('injection', 'Injection'),
            ('cream', 'Cream/Ointment'),
            ('drops', 'Drops'),
            ('inhaler', 'Inhaler'),
            ('patch', 'Patch'),
            ('suppository', 'Suppository'),
            ('powder', 'Powder'),
            ('other', 'Other'),
        ],
        tracking=True,
        help='Form in which medicine is administered'
    )
    
    description = fields.Text(
        string='Description',
        help='Detailed description, uses, dosage information, etc.'
    )
    
    price = fields.Float(
        string='Unit Price (KES)',
        required=True,
        digits=(10, 2),
        tracking=True,
        help='Price per unit in Kenyan Shillings (KES)'
    )
    
    # Regulatory & Safety Fields
    requires_prescription = fields.Boolean(
        string='Requires Prescription',
        default=False,
        tracking=True,
        help='Check if this is a prescription-only medicine (POM)'
    )
    
    is_controlled_substance = fields.Boolean(
        string='Controlled Substance',
        default=False,
        tracking=True,
        help='Narcotic or controlled drug requiring special register'
    )
    
    ppb_registration = fields.Char(
        string='PPB Registration No.',
        tracking=True,
        help='Pharmacy and Poisons Board (Kenya) registration number'
    )
    
    storage_condition = fields.Selection(
        string='Storage Condition',
        selection=[
            ('room_temp', 'Room Temperature (15-25°C)'),
            ('cool', 'Cool Place (8-15°C)'),
            ('refrigerated', 'Refrigerated (2-8°C)'),
            ('frozen', 'Frozen (Below 0°C)'),
            ('controlled', 'Controlled Room Temperature'),
        ],
        default='room_temp',
        help='Required storage conditions'
    )
    
    expiry_date = fields.Date(
        string='Expiry Date',
        tracking=True,
        help='Medicine expiry date (will be replaced by batch tracking)'
    )
    
    quantity_in_stock = fields.Integer(
        string='Quantity in Stock',
        default=0,
        tracking=True,
        help='Current stock quantity in units'
    )
    
    supplier_id = fields.Many2one(
        comodel_name='medicine.supplier',
        string='Primary Supplier',
        tracking=True,
        help='Default supplier for this medicine'
    )
    
    batch_number = fields.Char(
        string='Batch Number',
        help='Manufacturing batch number'
    )
    
    manufacturing_date = fields.Date(
        string='Manufacturing Date',
        help='Date when medicine was manufactured'
    )
    
    days_until_expiry = fields.Integer(
        string='Days Until Expiry',
        compute='_compute_days_until_expiry',
        store=False,
        help='Number of days until medicine expires'
    )
    
    is_expired = fields.Boolean(
        string='Is Expired',
        compute='_compute_is_expired',
        store=False,
        help='Indicates if medicine has expired'
    )
    
    low_stock_alert = fields.Integer(
        string='Low Stock Alert Level',
        default=10,
        help='Alert when stock falls below this quantity'
    )
    
    reorder_level = fields.Integer(
        string='Reorder Level',
        default=20,
        help='Reorder when stock reaches this level'
    )
    
    maximum_stock_level = fields.Integer(
        string='Maximum Stock Level',
        default=500,
        help='Maximum stock to maintain'
    )
    
    is_low_stock = fields.Boolean(
        string='Low Stock',
        compute='_compute_is_low_stock',
        store=False,
        help='Indicates if stock is below alert level'
    )
    
    total_value = fields.Float(
        string='Total Stock Value (KES)',
        compute='_compute_total_value',
        store=False,
        help='Total value of stock in KES'
    )
    
    active = fields.Boolean(
        string='Active',
        default=True,
        help='Enable/disable this medicine'
    )
    
    @api.depends('expiry_date')
    def _compute_days_until_expiry(self):
        """Calculate days remaining until expiry"""
        from datetime import date
        for record in self:
            if record.expiry_date:
                today = date.today()
                delta = record.expiry_date - today
                record.days_until_expiry = delta.days
            else:
                record.days_until_expiry = 0
    
    @api.depends('expiry_date')
    def _compute_is_expired(self):
        """Check if medicine is expired"""
        from datetime import date
        for record in self:
            if record.expiry_date:
                record.is_expired = record.expiry_date < date.today()
            else:
                record.is_expired = False
    
    @api.depends('quantity_in_stock', 'low_stock_alert')
    def _compute_is_low_stock(self):
        """Check if stock is low"""
        for record in self:
            record.is_low_stock = record.quantity_in_stock <= record.low_stock_alert
    
    @api.depends('quantity_in_stock', 'price')
    def _compute_total_value(self):
        """Calculate total stock value"""
        for record in self:
            record.total_value = record.quantity_in_stock * record.price
    
    def action_view_sales(self):
        """View sales transactions for this medicine"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Sales Transactions',
            'view_mode': 'list,form',
            'res_model': 'sale.transaction',
            'domain': [('medicine_id', '=', self.id)],
            'context': {'default_medicine_id': self.id},
        }
