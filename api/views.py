from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import HistoryOrder, Table, Order, Product
from .serializers import HistoryOrderSerializer, TableSerializer, OrderSerializer, ProductSerializer
from .functions import move_order_to_history

class TableViewSet(viewsets.ModelViewSet):
    queryset = Table.objects.all()
    serializer_class = TableSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().select_related('table').prefetch_related('items__product')
    serializer_class = OrderSerializer

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        order = self.get_object()

        if order.status == 'paid':
            return Response(
                {"detail": "Order already paid"},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.status = 'paid'
        order.save()

        history_order = move_order_to_history(order)

        return Response(
            {"message": "Order paid and archived", "history_order_id": history_order.id},
            status=status.HTTP_200_OK
        )

class HistoryOrderViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = HistoryOrder.objects.all().prefetch_related('products')
    serializer_class = HistoryOrderSerializer
