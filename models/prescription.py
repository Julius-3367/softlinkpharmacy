from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Prescription(models.Model):
    _name = 'medicine.prescription'
    _description = 'Medical Prescription'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'prescription_date desc, name'
    
    name = fields.Char(
        string='Prescription Number',
        required=True,
        copy=False,
        readonly=True,
        default='New',
        help='Unique prescription reference number'
    )
    
    prescription_date = fields.Date(
        string='Prescription Date',
        required=True,
        default=fields.Date.context_today,
        tracking=True,
        help='Date when prescription was issued'
    )
    
    patient_name = fields.Char(
        string='Patient Name',
        required=True,
        tracking=True,
        help='Full name of the patient'
    )
    
    patient_age = fields.Integer(
        string='Patient Age',
        help='Age of the patient'
    )
    
    patient_gender = fields.Selection(
        string='Gender',
        selection=[
            ('male', 'Male'),
            ('female', 'Female'),
            ('other', 'Other'),
        ],
        help='Patient gender'
    )
    
    patient_phone = fields.Char(
        string='Patient Phone',
        help='Patient contact number'
    )
    
    patient_address = fields.Text(
        string='Patient Address',
        help='Patient residential address'
    )
    
    doctor_name = fields.Char(
        string='Doctor Name',
        required=True,
        tracking=True,
        help='Name of prescribing doctor'
    )
    
    doctor_license = fields.Char(
        string='Doctor License No.',
        tracking=True,
        help='Medical practitioner license number'
    )
    
    doctor_phone = fields.Char(
        string='Doctor Phone',
        help='Doctor contact number'
    )
    
    doctor_facility = fields.Char(
        string='Medical Facility',
        help='Hospital or clinic name'
    )
    
    medicine_id = fields.Many2one(
        comodel_name='medicine.product',
        string='Medicine',
        required=True,
        tracking=True,
        help='Prescribed medicine'
    )
    
    dosage_instructions = fields.Text(
        string='Dosage Instructions',
        required=True,
        help='How to take the medicine (e.g., 1 tablet twice daily)'
    )
    
    quantity_prescribed = fields.Integer(
        string='Quantity Prescribed',
        required=True,
        help='Number of units prescribed'
    )
    
    duration_days = fields.Integer(
        string='Duration (Days)',
        help='Treatment duration in days'
    )
    
    diagnosis = fields.Text(
        string='Diagnosis',
        help='Medical condition or diagnosis'
    )
    
    special_instructions = fields.Text(
        string='Special Instructions',
        help='Any special warnings or instructions'
    )
    
    is_dispensed = fields.Boolean(
        string='Dispensed',
        default=False,
        tracking=True,
        help='Has this prescription been dispensed?'
    )
    
    dispensed_date = fields.Datetime(
        string='Dispensed Date',
        readonly=True,
        help='Date and time when prescription was dispensed'
    )
    
    dispensed_by = fields.Many2one(
        comodel_name='res.users',
        string='Dispensed By',
        readonly=True,
        help='Pharmacist who dispensed'
    )
    
    sale_transaction_id = fields.Many2one(
        comodel_name='sale.transaction',
        string='Sale Transaction',
        readonly=True,
        help='Related sale transaction'
    )
    
    attachment_ids = fields.Many2many(
        comodel_name='ir.attachment',
        string='Prescription Images',
        help='Attach scanned prescription documents'
    )
    
    state = fields.Selection(
        string='Status',
        selection=[
            ('new', 'New'),
            ('verified', 'Verified'),
            ('dispensed', 'Dispensed'),
            ('cancelled', 'Cancelled'),
        ],
        default='new',
        tracking=True,
        help='Prescription status'
    )
    
    active = fields.Boolean(
        string='Active',
        default=True,
        help='Enable/disable this prescription'
    )
    
    notes = fields.Text(
        string='Notes',
        help='Additional notes'
    )
    
    @api.model
    def create(self, vals):
        """Generate prescription number on create"""
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('medicine.prescription') or 'New'
        return super().create(vals)
    
    @api.constrains('quantity_prescribed')
    def _check_quantity(self):
        """Validate quantity"""
        for record in self:
            if record.quantity_prescribed <= 0:
                raise ValidationError('Prescribed quantity must be greater than zero!')
    
    def action_verify(self):
        """Verify prescription (pharmacist check)"""
        self.ensure_one()
        self.write({'state': 'verified'})
        return True
    
    def action_dispense(self):
        """Mark prescription as dispensed"""
        self.ensure_one()
        self.write({
            'state': 'dispensed',
            'is_dispensed': True,
            'dispensed_date': fields.Datetime.now(),
            'dispensed_by': self.env.user.id,
        })
        return True
    
    def action_cancel(self):
        """Cancel prescription"""
        self.ensure_one()
        self.write({'state': 'cancelled'})
        return True
