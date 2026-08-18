from odoo import api, models

# Estados en los que todavía tiene sentido mover el origen: una vez que el
# movimiento reservó o se hizo, tocarlo sería reescribir historia de inventario.
_ESTADOS_ABIERTOS = ("draft", "waiting", "confirmed")


class StockMove(models.Model):
    _inherit = "stock.move"

    @api.model_create_multi
    def create(self, vals_list):
        moves = super().create(vals_list)
        moves._yaguven_acotar_origen_al_vendedor()
        return moves

    def _yaguven_acotar_origen_al_vendedor(self):
        """Baja el origen del movimiento a la ubicación del vendedor del pedido.

        La palabra es *acotar*, no *redirigir*: sólo se aplica si la ubicación
        configurada está DENTRO de la que el movimiento ya traía. Con eso el módulo
        no puede sacar mercadería de otro almacén ni romper una ruta de varios pasos
        — a lo sumo elige una ubicación más precisa dentro de la misma.

        Se mira el vendedor del pedido (`order_id.user_id`) y no el usuario que
        confirma, por el mismo motivo que el diario: quien confirma puede ser
        administración, y el mostrador del que sale la mercadería sigue siendo el
        del vendedor.
        """
        for move in self:
            if move.state not in _ESTADOS_ABIERTOS:
                continue
            if move.picking_code != "outgoing":
                continue
            linea = move.sale_line_id
            if not linea:
                continue
            ubicacion = linea.order_id.user_id.sudo().default_stock_location_id
            origen = move.location_id
            if not ubicacion or not origen or ubicacion == origen:
                continue
            if ubicacion.usage != "internal":
                continue
            if ubicacion.company_id and ubicacion.company_id != move.company_id:
                continue
            # `parent_path` es la materialización del árbol de ubicaciones:
            # 'DC/Existencias' es '4/5/' y 'DC/Existencias/Repuestos' es '4/5/22/'.
            # Que una empiece con la otra es exactamente "está adentro de".
            if not ubicacion.parent_path or not origen.parent_path:
                continue
            if not ubicacion.parent_path.startswith(origen.parent_path):
                continue
            move.location_id = ubicacion
