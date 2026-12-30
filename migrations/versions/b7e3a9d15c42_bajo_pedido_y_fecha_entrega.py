"""bajo_pedido_y_fecha_entrega

productos: agrega bajo_pedido, para los productos que se preparan al recibir el
pedido y se venden sin controlar stock.
venta_items: agrega bajo_pedido, la copia del valor del producto en cada línea.
ventas: agrega fecha_entrega, el día acordado para entregar el pedido.

Datos:
- Todos los productos existentes quedan en true: desde esta migración se venden
  sin validar ni descontar stock. Su stock guardado y su kardex no cambian. Para
  que un producto vuelva a controlar stock se edita con bajo_pedido en false.
- Las líneas de ventas pendientes quedan en true, como sus productos. Las de
  ventas confirmadas o canceladas quedan en false: se vendieron con stock.
- Las ventas existentes quedan sin fecha de entrega.

Los valores por defecto se conservan en la base para que una versión anterior de
la API, que no conoce las columnas, pueda seguir escribiendo durante el
despliegue.

Revision ID: b7e3a9d15c42
Revises: f2b8d4c6a1e3
Create Date: 2026-12-30 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b7e3a9d15c42'
down_revision: Union[str, Sequence[str], None] = 'f2b8d4c6a1e3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Agrega las tres columnas y marca las líneas de las ventas pendientes."""
    op.add_column(
        'productos',
        sa.Column('bajo_pedido', sa.Boolean(), server_default=sa.true(), nullable=False),
        schema='public',
    )
    op.add_column(
        'venta_items',
        sa.Column('bajo_pedido', sa.Boolean(), server_default=sa.false(), nullable=False),
        schema='public',
    )
    op.execute(
        """
        UPDATE public.venta_items i
        SET bajo_pedido = true
        FROM public.ventas v
        WHERE v.id = i.venta_id AND v.estado = 'PENDIENTE'
        """
    )
    op.add_column('ventas', sa.Column('fecha_entrega', sa.Date(), nullable=True), schema='public')


def downgrade() -> None:
    """Quita las tres columnas."""
    op.drop_column('ventas', 'fecha_entrega', schema='public')
    op.drop_column('venta_items', 'bajo_pedido', schema='public')
    op.drop_column('productos', 'bajo_pedido', schema='public')
