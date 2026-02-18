from rest_framework import serializers
from .models import HistoryOrder, HistoryOrderItem, Order, OrderItem, Product, Table

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'

class OrderItemSerializer(serializers.ModelSerializer):
    productId = serializers.IntegerField(source='product.id')
    name = serializers.CharField(source='product.name', read_only=True)
    price = serializers.DecimalField(
        source='product.price',
        max_digits=8,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = OrderItem
        fields = ['productId', 'name', 'price', 'quantity']


class OrderSerializer(serializers.ModelSerializer):
    products = OrderItemSerializer(source='items', many=True)

    class Meta:
        model = Order
        fields = ['id', 'table', 'products', 'total', 'status', 'created_at']

    def create(self, validated_data):
        products_data = validated_data.pop('items')
        order = Order.objects.create(**validated_data)

        for item in products_data:
            OrderItem.objects.create(
                order=order,
                product_id=item['product']['id'],
                quantity=item['quantity']
            )

        order.calculate_total()
        return order

    def update(self, instance, validated_data):
        products_data = validated_data.pop('items', None)

        instance = super().update(instance, validated_data)

        if products_data is not None:
            instance.items.all().delete()

            for item in products_data:
                OrderItem.objects.create(
                    order=instance,
                    product_id=item['product']['id'],
                    quantity=item['quantity']
                )

        instance.calculate_total()
        return instance



class TableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = '__all__'

class HistoryOrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = HistoryOrderItem
        fields = ['name', 'price', 'quantity']

class HistoryOrderSerializer(serializers.ModelSerializer):
    products = HistoryOrderItemSerializer(many=True)

    class Meta:
        model = HistoryOrder
        fields = ['id', 'table_number', 'products', 'total', 'paid_at']


