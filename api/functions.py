from .models import Order, HistoryOrder, HistoryOrderItem

def move_order_to_history(order: Order):
    history_order = HistoryOrder.objects.create(
        table_number=order.table.number,
        total=order.total,
    )

    for item in order.items.all():
        HistoryOrderItem.objects.create(
            order=history_order,
            name=item.product.name,
            price=item.product.price,
            quantity=item.quantity,
        )

    order.delete()
    return history_order
