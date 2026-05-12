from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError


class GudangTransfer(models.Model):
    _name = 'gudang.transfer'
    _description = 'Internal Stock Transfer'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'scheduled_date desc, id des'

    # ─── IDENTITY ────────────────────────────────────────────────
    name = fields.Char(
        string='Transfer Reference',
        required=True,
        copy=False,
        readonly=True,
        default='New',
        tracking=True,
    )
    transfer_type = fields.Selection([
        ('internal',     '🔄 Internal Relocation'),
        ('replenishment','📦 Replenishment'),
        ('staging',      '🏗️ Staging / Pre-shipment'),
        ('quarantine',   '🔬 Quarantine / QC'),
    ], string='Transfer Type', default='internal', required=True, tracking=True)
    # ─── LOCATIONS ───────────────────────────────────────────────
    location_src_id = fields.Many2one(
        'gudang.lokasi',
        string='Source Location',
        required=True,
        domain=[('tipe_lokasi', 'in', ['gudang', 'rak'])],
        tracking=True,
    )
    location_dest_id = fields.Many2one(
        'gudang.lokasi',
        string='Destination Location',
        required=True,
        domain=[('tipe_lokasi', 'in', ['gudang', 'rak'])],
        tracking=True,
    )
    # ─── SCHEDULING ──────────────────────────────────────────────
    scheduled_date = fields.Date(
        string='Scheduled Date',
        required=True,
        default=fields.Date.context_today,
        tracking=True,
    )
    date_done = fields.Date(
        string='Completion Date',
        readonly=True,
        copy=False,
    )
    # ─── PEOPLE ──────────────────────────────────────────────────
    requested_by = fields.Many2one(
        'res.users',
        string='Requested By',
        default=lambda self: self.env.user,
        readonly=True,
    )
    approved_by = fields.Many2one(
        'res.users',
        string='Approved By',
        readonly=True,
        copy=False,
    )
    carried_by = fields.Many2one(
        'res.users',
        string='Carried Out By',
        tracking=True,
    )
    # ─── STATE ───────────────────────────────────────────────────
    state = fields.Selection([
        ('draft',       '📝 Draft'),
        ('requested',   '📨 Requested'),
        ('approved',    '✅ Approved'),
        ('in_progress', '🔄 In Progress'),
        ('done',        '✔️ Done'),
        ('rejected',    '❌ Rejected'),
        ('cancelled',   '🚫 Cancelled'),
    ], string='Status', default='draft', tracking=True, copy=False)
     # ─── LINES ───────────────────────────────────────────────────
    line_ids = fields.One2many(
        'gudang.transfer.line',
        'transfer_id',
        string='Transfer Lines',
    )
    # ─── COMPUTED SUMMARY ────────────────────────────────────────
    total_products = fields.Integer(
        string='Total Products',
        compute='_compute_summary',
        store=True,
    )
    total_qty_requested = fields.Float(
        string='Total Qty Requested',
        compute='_compute_summary',
        store=True,
    )
    total_qty_done = fields.Float(
        string='Total Qty Done',
        compute='_compute_summary',
        store=True,
    )
    # Apakah ada perbedaan antara qty requested vs done?
    has_backorder = fields.Boolean(
        string='Has Backorder?',
        compute='_compute_summary',
        store=True,
        help='True if any line has qty_done < qty_requested',
    )

    notes = fields.Text(string='Notes / Reason')
    rejection_reason = fields.Text(string='Rejection Reason', readonly=True)
