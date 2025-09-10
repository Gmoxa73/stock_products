from decimal import Decimal

from rest_framework import serializers

from stocks_products.logistic.models import Product, StockProduct, Stock


class ProductSerializer(serializers.ModelSerializer):
    # настройте сериализатор для продукта
    class Meta:
        model = Product
        fields = '__all__'


class ProductPositionSerializer(serializers.ModelSerializer):
    # настройте сериализатор для позиции продукта на складе
    class Meta:
        model = StockProduct
        fields = ('product', 'quantity', 'price')


class StockSerializer(serializers.ModelSerializer):
    positions = ProductPositionSerializer(many=True)
    # настройте сериализатор для склада
    class Meta:
        model = Stock
        fields = ('id', 'address', 'positions')


    def create(self, validated_data):
        positions_data = validated_data.pop('positions')
        stock = Stock.objects.create(**validated_data)

        # создаём записи StockProduct
        for pos in positions_data:
            StockProduct.objects.create(
                stock=stock,
                product=pos['product'],
                quantity=pos.get('quantity', 1),
                price=pos.get('price', Decimal('0.0'))
            )
        return stock

    def update(self, instance, validated_data):
        positions_data = validated_data.pop('positions')
        # Обновляем основные поля склада
        instance.address = validated_data.get('address', instance.address)
        instance.save()

        # Обновляем существующие позиции или создаём новые через update_or_create
        for pos in positions_data:
            product = pos['product']
            StockProduct.objects.update_or_create(
                stock=instance,
                product=product,
                defaults={
                    'quantity': pos.get('quantity', 1),
                    'price': pos.get('price', Decimal('0.0')),
                }
            )

        return instance
