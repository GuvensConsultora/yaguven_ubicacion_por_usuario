from odoo import models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    def _yaguven_texto_desde(self, product):
        """Texto de la columna «Desde» del recibo de entrega para un producto.

        Validada la entrega, el recibo agrupa las líneas por producto y en ese
        agrupamiento se pierde la ubicación de cada una: por eso se vuelve a las
        líneas de operación (`move_line_ids`), que son las que guardan de qué
        sububicación salió —o, antes de validar, de cuál se reservó— cada unidad.

        Se muestra el nombre corto (`Galpón nuevo`, no `DC/Existencias/Galpón
        nuevo`): en el depósito nadie dice la ruta completa. Si el producto salió
        de más de un lugar, se reparte con la cantidad de cada uno.
        """
        self.ensure_one()
        cantidades = {}
        for linea in self.move_line_ids.filtered(lambda l: l.product_id == product):
            cantidades[linea.location_id] = cantidades.get(linea.location_id, 0.0) + linea.quantity
        if not cantidades:
            return ""
        if len(cantidades) == 1:
            return next(iter(cantidades)).name
        formato = lambda q: int(q) if q == int(q) else q
        return " · ".join(f"{ubicacion.name} ({formato(q)})" for ubicacion, q in cantidades.items())
