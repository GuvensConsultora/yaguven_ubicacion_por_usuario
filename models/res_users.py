from odoo import fields, models


class ResUsers(models.Model):
    _inherit = "res.users"

    default_stock_location_id = fields.Many2one(
        comodel_name="stock.location",
        string="Ubicación de stock por defecto",
        domain="[('usage', '=', 'internal')]",
        help="Ubicación desde la que salen las entregas de los pedidos donde este "
             "usuario figura como vendedor. Sólo se aplica si está dentro de la "
             "ubicación que la ruta del almacén ya había elegido. Si se deja vacía, "
             "la entrega sale de donde salía siempre.",
    )
