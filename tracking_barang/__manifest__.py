{
    'name': 'Tracking Barang Online',
    'version': '1.0',
    'category': 'Inventory',
    'summary': 'Modul untuk tracking barang online',
    'description': 'Modul sederhana untuk melacak barang/produk yang dijual secara online',
    'author': 'Developer',
    'depends': ['base', 'sale', 'stock'],
    'data': [
        'security/ir.model.access.csv',
        'views/tracking_barang_views.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'auto_install': False,
}
