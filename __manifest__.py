{
    "name": "Ubicación de stock por vendedor",
    "summary": "Las entregas de un pedido salen de la ubicación asignada a su vendedor",
    "description": """
Ubicación de stock por vendedor
===============================

Cuando varias unidades de negocio conviven dentro de un mismo almacén —cada una con
su ubicación: mostrador, planta alta, casa de repuestos—, Odoo no distingue de cuál
sacar. La entrega nace apuntando a la ubicación de stock del almacén y la reserva
puede tomar de cualquiera de sus ubicaciones hijas.

Este módulo agrega una ubicación opcional en la ficha del usuario. Las entregas de
los pedidos donde ese usuario es el vendedor salen de esa ubicación.

Sólo **acota** dentro de lo que la ruta ya eligió: la ubicación configurada se aplica
únicamente si está dentro de la que el movimiento ya traía. Nunca redirige mercadería
a otro almacén ni cambia la ruta.

El campo nace vacío: mientras nadie cargue una ubicación en ningún usuario, ningún
movimiento cambia.

Además, el recibo de entrega muestra una columna «Desde» con la sububicación de la que
sale cada producto (o de la que se reservó, si la entrega todavía no se validó).
""",
    "author": "Yagüven C.G.",
    "website": "https://yaguven.com",
    "category": "Inventory/Inventory",
    "version": "19.0.1.1.0",
    "license": "LGPL-3",
    "depends": ["stock", "sale_stock"],
    "data": [
        "views/res_users_views.xml",
        "views/report_deliveryslip.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
