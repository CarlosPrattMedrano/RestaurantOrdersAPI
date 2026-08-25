"""
Serializers module for the Restaurant Orders API
Serializers are used to convert Django model instances to JSON and validate incoming JSON data.
They are essential for API endpoints to communicate with the frontend.
"""
from rest_framework import serializers
from .models import HistoryOrder, HistoryOrderItem, Order, OrderItem, Product, Table


class ProductSerializer(serializers.ModelSerializer):
    """
    Serializer for the Product model.
    Converts Product database records to/from JSON.
    Fields exposed: all fields from the Product model (id, name, price, etc.)
    """
    class Meta:
        model = Product
        fields = '__all__'  # Include all fields from the Product model


class OrderItemSerializer(serializers.ModelSerializer):
    """
    Serializer for individual items within an order (OrderItem model).
    This serializer customizes the output to include product details (id, name, price)
    instead of just showing the product foreign key ID.
    """
    # Extract and display the product ID
    productId = serializers.IntegerField(source='product.id')
    
    # Display the product name (read-only, comes from related Product)
    name = serializers.CharField(source='product.name', read_only=True)
    
    # Display the product price (read-only, comes from related Product)
    price = serializers.DecimalField(
        source='product.price',
        max_digits=8,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = OrderItem
        # Only expose: product ID, product name, product price, and quantity ordered
        fields = ['productId', 'name', 'price', 'quantity']


class OrderSerializer(serializers.ModelSerializer):
    """
    Serializer for the Order model.
    Handles creating, updating, and displaying orders with their associated items.
    Nested serializer: includes OrderItems using a custom "products" field.
    """
    # Nest OrderItem serializer for all items in this order (source='items' from the Order model)
    products = OrderItemSerializer(source='items', many=True)

    class Meta:
        model = Order
        # Expose order ID, associated table, products (items), total cost, status, and creation timestamp
        fields = ['id', 'table', 'products', 'total', 'status', 'created_at']

    def create(self, validated_data):
        """
        Custom create method to handle nested OrderItem creation.
        When creating an order, we also need to create its associated OrderItems.
        """
        # Extract the items data (which comes as 'items' from the model, but 'products' in the API)
        products_data = validated_data.pop('items')
        
        # Create the Order object with the remaining validated data (table, status, etc.)
        order = Order.objects.create(**validated_data)

        # Create OrderItem records for each product in the order
        for item in products_data:
            OrderItem.objects.create(
                order=order,
                product_id=item['product']['id'],  # Reference the product by its ID
                quantity=item['quantity']  # Store the quantity ordered
            )

        # Calculate and save the total cost of the order
        order.calculate_total()
        return order

    def update(self, instance, validated_data):
        """
        Custom update method to handle nested OrderItem updates.
        When updating an order, we replace all items with the new ones provided.
        """
        # Extract the items data (if provided in the update)
        products_data = validated_data.pop('items', None)

        # Update the Order object with any changed data (status, table, etc.)
        instance = super().update(instance, validated_data)

        # If new items were provided, replace all old items with new ones
        if products_data is not None:
            # Delete all existing items for this order
            instance.items.all().delete()

            # Create new OrderItem records with the updated data
            for item in products_data:
                OrderItem.objects.create(
                    order=instance,
                    product_id=item['product']['id'],
                    quantity=item['quantity']
                )

        # Recalculate and save the total cost
        instance.calculate_total()
        return instance


class TableSerializer(serializers.ModelSerializer):
    """
    Serializer for the Table model.
    Converts Table database records to/from JSON.
    Fields exposed: all fields from the Table model (id, table_number, capacity, etc.)
    """
    class Meta:
        model = Table
        fields = '__all__'  # Include all fields from the Table model

class HistoryOrderItemSerializer(serializers.ModelSerializer):
    """
    Serializer for historical order items (HistoryOrderItem model).
    This is a snapshot of what was ordered, used in the order history/receipt.
    Stores the name, price, and quantity at the time the order was placed.
    """
    class Meta:
        model = HistoryOrderItem
        # Expose: product name at time of order, price at time of order, quantity
        fields = ['name', 'price', 'quantity']

class HistoryOrderSerializer(serializers.ModelSerializer):
    """
    Serializer for historical orders (HistoryOrder model).
    This stores a snapshot of completed orders for record-keeping/receipts.
    Includes a nested list of historical items that were part of this order.
    """
    # Nest HistoryOrderItems to show all products from this historical order
    products = HistoryOrderItemSerializer(many=True)

    class Meta:
        model = HistoryOrder
        # Expose: order ID, table number, products ordered, total cost, and when payment was made
        fields = ['id', 'table_number', 'products', 'total', 'paid_at']


