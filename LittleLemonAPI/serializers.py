from rest_framework import serializers
from .models import Category, Cart, MenuItem, Order, OrderItem
from rest_framework.validators import UniqueTogetherValidator
from django.contrib.auth.models import User

class CategorySerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Category
        fields = [
            'slug',
            'title',
        ]

class MenuItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = [
            'title',
            'price',
            'featured',
            'category',
        ]

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = [
            'order',
            'menuitem',
            'quantity',
            'unit_price',
            'price',
        ]
        validators = [UniqueTogetherValidator(
            queryset= OrderItem.objects.all(),
            fields= [
                'order',
                'menuitem'
            ]
        )]

class OrderSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(
        queryset = User.objects.all(),
        default = serializers.CurrentUserDefault()
    )
    orderitem = OrderItemSerializer(many=True, read_only=True, source='orderitem_set')
    class Meta:
        model = Order
        fields = [
            'id',
            'user',
            'delivery_crew',
            'status',
            'total',
            'date',
            'orderitem',
        ]
        extra_kwargs = {
            'total': {'read_only': True},
            'date': {'read_only': True},
        }




class CartSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(
        queryset = User.objects.all(),
        default = serializers.CurrentUserDefault()
    )
    class Meta:
        model = Cart
        fields = [
            'user',
            'menuitem',
            'quantity',
            'unit_price',
            'price',
        ]
        validators = [UniqueTogetherValidator(
            queryset= Cart.objects.all(),
            fields= [
                'menuitem',
                'user',
            ]
        )]
        extra_kwargs = {
            'unit_price': {'read_only': True},
            'price': {'read_only': True},
        }