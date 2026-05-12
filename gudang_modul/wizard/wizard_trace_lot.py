from odoo import models, fields, api


class WizardTraceLot(models.TransientModel):
    _name = 'wizard.trace.lot'
    _description = 'Wizard Traceability Lot'

    lot_id = fields.Many2one('gudang.lot', string='Lot', required=True)

    # ─── INFO UPSTREAM (dari mana lot ini berasal) ────────────────
    info_upstream = fields.Text(
        string='📦 Asal Lot (Upstream)',
        compute='_compute_trace',
    )
    # ─── INFO DOWNSTREAM (kemana lot ini pergi) ───────────────────
    info_downstream = fields.Text(
        string='🚚 Distribusi Lot (Downstream)',
        compute='_compute_trace',
    )
    # ─── RINGKASAN ────────────────────────────────────────────────
    ringkasan = fields.Text(
        string='📊 Ringkasan',
        compute='_compute_trace',
    )

    @api.depends('lot_id')
    def _compute_trace(self):
        for rec in self:
            if not rec.lot_id:
                rec.info_upstream = rec.info_downstream = rec.ringkasan = '-'
                continue

            lot = rec.lot_id

            # ── UPSTREAM ──────────────────────────────────────────
            upstream_lines = []
            for line in lot.penerimaan_line_ids:
                p = line.penerimaan_id
                if p.state == 'done':
                    upstream_lines.append(
                        f"  [{p.tanggal}] {p.nomor} | "
                        f"Supplier: {p.nama_supplier or '-'} | "
                        f"Qty: {line.qty_diterima} {line.satuan} | "
                        f"Lokasi: {line.lokasi_tujuan_id.complete_name or '-'}"
                    )
            rec.info_upstream = '\n'.join(upstream_lines) if upstream_lines else '(Belum ada penerimaan)'

            # ── DOWNSTREAM ────────────────────────────────────────
            downstream_lines = []
            for line in lot.pengeluaran_line_ids:
                p = line.pengeluaran_id
                if p.state == 'done':
                    downstream_lines.append(
                        f"  [{p.tanggal}] {p.nomor} | "
                        f"Penerima: {p.nama_penerima or '-'} | "
                        f"Qty: {line.qty_keluar} {line.satuan} | "
                        f"Tipe: {p.tipe_pengeluaran}"
                    )
            rec.info_downstream = '\n'.join(downstream_lines) if downstream_lines else '(Belum ada pengeluaran)'

            # ── RINGKASAN ─────────────────────────────────────────
            rec.ringkasan = (
                f"Produk      : {lot.produk_id.name} [{lot.produk_id.kode_produk}]\n"
                f"Nomor Lot   : {lot.name}\n"
                f"Supplier    : {lot.nama_supplier or '-'}\n"
                f"Tgl Produksi: {lot.tanggal_produksi or '-'}\n"
                f"Tgl Expired : {lot.tanggal_expired or '-'}\n"
                f"Sisa Hari   : {lot.sisa_hari} hari\n"
                f"─────────────────────────────\n"
                f"Total Masuk : {lot.qty_masuk} {lot.satuan}\n"
                f"Total Keluar: {lot.qty_keluar} {lot.satuan}\n"
                f"Sisa Stok   : {lot.qty_sisa} {lot.satuan}\n"
                f"Lokasi Skrg : {lot.lokasi_sekarang_id.complete_name if lot.lokasi_sekarang_id else 'Sudah Habis'}\n"
                f"Status      : {lot.state}"
            )