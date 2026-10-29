# Ubicación de stock por vendedor

Las entregas de un pedido salen de la ubicación asignada al vendedor de ese pedido.

## Problema

Cuando varias unidades de negocio conviven dentro de un mismo almacén —mostrador, planta
alta, casa de repuestos, cada una con su ubicación—, Odoo no distingue de cuál sacar. El
usuario se ata a un **almacén** (`property_warehouse_id`), no a una ubicación: la entrega
nace apuntando a la ubicación de stock del almacén y la reserva puede tomar de cualquiera
de sus hijas.

El resultado es que una venta del mostrador de repuestos puede descontar mercadería que
está físicamente en otro sector.

## Qué hace

Agrega `default_stock_location_id` en `res.users`. Cuando un movimiento de salida nace de
una línea de pedido de venta, se baja su ubicación de origen a la del **vendedor del
pedido**.

El campo nace **vacío**: mientras nadie cargue una ubicación en ningún usuario, ningún
movimiento cambia.

## Cómo funciona

Se hereda `stock.move.create()`. La operación es **acotar**, no redirigir: la ubicación
configurada se aplica sólo si está **dentro** de la que el movimiento ya traía.

Eso se resuelve con `parent_path`, que es la materialización del árbol de ubicaciones:
`DC/Existencias` es `4/5/` y `DC/Existencias/Repuestos` es `4/5/22/`. Que una empiece con
la otra es exactamente "está adentro de". Así el módulo no puede sacar mercadería de otro
almacén ni romper una ruta de varios pasos: a lo sumo elige una ubicación más precisa
dentro de la misma.

El vendedor se toma de `order_id.user_id` y no del usuario que confirma, por el mismo
motivo que el diario: quien confirma puede ser administración, y el mostrador del que sale
la mercadería sigue siendo el del vendedor.

Sólo se tocan movimientos **de salida** y en estado abierto (`draft`, `waiting`,
`confirmed`). Un movimiento ya reservado o hecho no se altera: sería reescribir historia
de inventario.

## Uso

Ajustes → Usuarios y Compañías → Usuarios → el usuario → pestaña **Preferencias** →
campo **Ubicación de stock por defecto**.

## Verificación

1. Con el campo vacío, confirmar un pedido: la entrega sale de la ubicación de siempre.
2. Cargar la ubicación en el vendedor y confirmar otro pedido: la línea de la entrega
   apunta a esa ubicación.
3. Confirmar un pedido de otro vendedor sin ubicación cargada: sale de la de siempre.
4. Cargar en un vendedor una ubicación de otro almacén y confirmar: **no se aplica** —
   la guarda de "está adentro de" lo impide.

## Efectos que hay que conocer antes de usarlo

- **Si la ubicación no tiene stock de ese producto, la entrega queda sin reservar.** Antes
  la reserva tomaba de cualquier ubicación del almacén y salía; ahora, si el producto no
  está en la ubicación del vendedor, aparece como no disponible. Es el comportamiento
  buscado, pero es un cambio visible para quien prepara los pedidos.
- **El picking sigue mostrando la ubicación del tipo de operación** en la cabecera; lo que
  manda para la reserva es la línea. Es cosmético.
- El módulo controla **de dónde sale** la mercadería, no **qué ve** el vendedor: al armar
  el presupuesto sigue viendo la disponibilidad de toda la compañía.

## Compatibilidad

Odoo 19.0.

## Columna «Desde» en el recibo de entrega (19.0.1.1.0)

El recibo de entrega (`stock.report_deliveryslip`) muestra de qué sububicación sale cada
producto. Validada la entrega, Odoo agrupa las líneas por producto antes de imprimir y en
ese agrupamiento se pierde la ubicación; `stock.picking._yaguven_texto_desde(product)` la
vuelve a armar desde `move_line_ids`. Nombre corto (`Galpón nuevo`); si salió de más de un
lugar, `Los Franceses (1) · Galpón nuevo (1)`. Antes de validar muestra lo reservado.

El Remito (AR) no se toca: es el documento para el cliente y la ubicación interna no le sirve.
