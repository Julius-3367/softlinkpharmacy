from odoo import models, fields, api


class MedicineSupplier(models.Model):
    _name = 'medicine.supplier'
    _description = 'Pharmaceutical Medicine Supplier'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'
    
    name = fields.Char(
        string='Supplier Name',
        required=True,
        tracking=True,
        help='Name of the pharmaceutical supplier'
    )
    
    phone = fields.Char(
        string='Phone Number',
        tracking=True,
        help='Contact phone number (format: +254XXXXXXXXX)'
    )
    
    email = fields.Char(
        string='Email Address',
        tracking=True,
        help='Contact email address'
    )
    
    address = fields.Text(
        string='Physical Address',
        tracking=True,
        help='Complete physical address'
    )
    
    city = fields.Char(
        string='City',
        help='City/Region in Kenya'
    )
    
    country = fields.Char(
        string='Country',
        default='Kenya',
        help='Country'
    )
    
    contact_person = fields.Char(
        string='Contact Person',
        help='Name of primary contact person'
    )
    
    website = fields.Char(
        string='Website',
        help='Supplier website URL'
    )
    
    total_medicines = fields.Integer(
        string='Medicines Supplied',
        compute='_compute_total_medicines',
        store=False,
        help='Number of unique medicines supplied'
    )
    
    total_purchase_value = fields.Float(
        string='Total Purchase Value (KES)',
        compute='_compute_total_purchase_value',
        store=False,
        help='Total value of all purchases from this supplier'
    )
    
    payment_terms = fields.Char(
        string='Payment Terms',
        help='E.g., 30 days, Cash on delivery, etc.'
    )
    
    active = fields.Boolean(
        string='Active',
        default=True,
        help='Enable/disable this supplier'
    )
    
    medicines_ids = fields.One2many(
        comodel_name='medicine.product',
        inverse_name='supplier_id',
        string='Medicines',
        help='Medicines supplied by this supplier'
    )
    
    lead_time_days = fields.Integer(
        string='Lead Time (Days)',
        default=7,
        help='Average delivery time in days'
    )
    
    rating = fields.Float(
        string='Rating',
        compute='_compute_rating',
        store=False,
        help='Supplier quality rating (0-5)'
    )
    
    notes = fields.Text(
        string='Notes',
        help='Additional notes about supplier'
    )
    
    @api.depends('medicines_ids')
    def _compute_total_medicines(self):
        """Count total medicines from this supplier"""
        for record in self:
            record.total_medicines = len(record.medicines_ids)
    
    @api.depends('medicines_ids.total_value')
    def _compute_total_purchase_value(self):
        """Calculate total purchase value"""
        for record in self:
            total = sum(medicine.total_value for medicine in record.medicines_ids)
            record.total_purchase_value = total
    
    def _compute_rating(self):
        """Calculate supplier rating - placeholder for future rating system"""
        for record in self:
            # Placeholder: in future, link to sales/transaction ratings
            record.rating = 5.0
    
    def action_view_medicines(self):
        """View all medicines from this supplier"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Medicines',
            'view_mode': 'list,form',
            'res_model': 'medicine.product',
            'domain': [('supplier_id', '=', self.id)],
            'context': {'default_supplier_id': self.id},
        }
