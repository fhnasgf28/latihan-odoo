from odoo import models, fields, api
from datetime import datetime


class TrackingBarang(models.Model):
    _name = 'tracking.barang'
    _description = 'Tracking Barang Online'
    _rec_name = 'nomor_tracking'

    nomor_tracking = fields.Char(string='Nomor Tracking', required=True, copy=False, readonly=True, default=lambda self: 'NEW')
    nama_barang = fields.Char(string='Nama Barang', required=True)
    deskripsi = fields.Text(string='Deskripsi')
    jumlah = fields.Integer(string='Jumlah', default=1, required=True)
    harga_satuan = fields.Float(string='Harga Satuan', required=True)
    total_harga = fields.Float(string='Total Harga', compute='_compute_total_harga', store=True)
    
    # Informasi penjual
    nama_penjual = fields.Char(string='Nama Penjual', required=True)
    kontak_penjual = fields.Char(string='Kontak Penjual')
    platform = fields.Selection([
        ('tokopedia', 'Tokopedia'),
        ('shopee', 'Shopee'),
        ('lazada', 'Lazada'),
        ('tiktok_shop', 'TikTok Shop'),
        ('marketplace_lain', 'Marketplace Lain'),
    ], string='Platform', required=True)
    
    # Informasi pengiriman
    nama_pembeli = fields.Char(string='Nama Pembeli', required=True)
    alamat_pengiriman = fields.Text(string='Alamat Pengiriman', required=True)
    nomor_resi = fields.Char(string='Nomor Resi')
    kurir = fields.Selection([
        ('jne', 'JNE'),
        ('tiki', 'TIKI'),
        ('pos', 'Pos Indonesia'),
        ('grab', 'Grab Express'),
        ('gojek', 'GojekSend'),
        ('kurir_lain', 'Kurir Lain'),
    ], string='Kurir Pengiriman')
    
    # Status tracking
    status = fields.Selection([
        ('pending', 'Pending'),
        ('disiapkan', 'Disiapkan'),
        ('dikirim', 'Dikirim'),
        ('dalam_perjalanan', 'Dalam Perjalanan'),
        ('tiba', 'Tiba di Tujuan'),
        ('diterima', 'Diterima'),
        ('dibatalkan', 'Dibatalkan'),
    ], string='Status', default='pending', required=True, track_visibility='always')
    
    # Timeline
    tanggal_order = fields.Datetime(string='Tanggal Order', default=fields.Datetime.now)
    tanggal_disiapkan = fields.Datetime(string='Tanggal Disiapkan')
    tanggal_dikirim = fields.Datetime(string='Tanggal Dikirim')
    tanggal_tiba = fields.Datetime(string='Tanggal Tiba')
    tanggal_diterima = fields.Datetime(string='Tanggal Diterima')
    
    catatan = fields.Text(string='Catatan')
    user_id = fields.Many2one('res.users', string='User', default=lambda self: self.env.user)
    create_date = fields.Datetime(string='Dibuat Pada', readonly=True)
    write_date = fields.Datetime(string='Diubah Pada', readonly=True)
    
    @api.model
    def create(self, vals):
        if vals.get('nomor_tracking', 'NEW') == 'NEW':
            vals['nomor_tracking'] = self.env['ir.sequence'].next_by_code('tracking.barang.sequence') or 'TRK/001'
        return super(TrackingBarang, self).create(vals)
    
    @api.depends('jumlah', 'harga_satuan')
    def _compute_total_harga(self):
        for record in self:
            record.total_harga = record.jumlah * record.harga_satuan
    
    def action_disiapkan(self):
        self.write({
            'status': 'disiapkan',
            'tanggal_disiapkan': fields.Datetime.now()
        })
    
    def action_dikirim(self):
        self.write({
            'status': 'dikirim',
            'tanggal_dikirim': fields.Datetime.now()
        })
    
    def action_dalam_perjalanan(self):
        self.write({
            'status': 'dalam_perjalanan',
        })
    
    def action_tiba(self):
        self.write({
            'status': 'tiba',
            'tanggal_tiba': fields.Datetime.now()
        })
    
    def action_diterima(self):
        self.write({
            'status': 'diterima',
            'tanggal_diterima': fields.Datetime.now()
        })
    
    def action_reset_ke_pending(self):
        self.write({'status': 'pending'})
