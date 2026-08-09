from django.contrib.auth.models import User, Group
from .models import Category, Cart, MenuItem, Order, OrderItem
from .serializers import CategorySerializer, CartSerializer, MenuItemSerializer, OrderSerializer, OrderItemSerializer
from rest_framework import generics, permissions, filters, status
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
import datetime

#custom permission for role validation
class IsManager(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user and request.user.groups.filter(name="Manager").exists():
            return True
        return False

# Create your views here.

#category view
class CategoryView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        permission_classes = [IsAuthenticated]
        if self.request.method != 'GET':
            permission_classes = [IsAuthenticated, IsAdminUser | IsManager]
        return [permission() for permission in permission_classes]

#menuitem view
class MenuItemView(generics.ListCreateAPIView):
    serializer_class = MenuItemSerializer
    
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['price'] 

    def get_queryset(self):
        queryset = MenuItem.objects.all()
        category_name = self.request.query_params.get('category')
        if category_name:
            queryset = queryset.filter(category__title__icontains=category_name)
        return queryset

    def get_permissions(self):
        permission_classes = [IsAuthenticated]
        if self.request.method != 'GET':
            permission_classes = [IsAuthenticated, IsAdminUser | IsManager]
        return [permission() for permission in permission_classes]

#singlemenuitem view
class SingleMenuItemView(generics.RetrieveUpdateDestroyAPIView):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer

    def get_permissions(self):
        permission_classes = [IsAuthenticated]
        if self.request.method != 'GET':
            permission_classes = [IsAuthenticated, IsAdminUser | IsManager]
        return [permission() for permission in permission_classes]

#order view
class OrderView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Manager').exists() or user.is_superuser:
            return Order.objects.all()
        elif user.groups.filter(name='Delivery Crew').exists():
            return Order.objects.filter(delivery_crew=user)
        else:
            return Order.objects.filter(user=user)
    
    def perform_create(self, serializer):
        cart_items = Cart.objects.filter(user=self.request.user)
        if not cart_items.exists():
            raise ValidationError('Cart is empty')
        
        total = sum([item.price for item in cart_items])
        order = serializer.save(user=self.request.user, total=total, date=datetime.date.today())
        
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                menuitem=item.menuitem,
                quantity=item.quantity,
                unit_price=item.unit_price,
                price=item.price
            )
        cart_items.delete()


#orderitem view
class OrderItemView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Manager').exists() or user.is_superuser:
            return Order.objects.all()
        elif user.groups.filter(name='Delivery Crew').exists():
            return Order.objects.filter(delivery_crew=user)
        else:
            return Order.objects.filter(user=user)

    def update(self, request, *args, **kwargs):
        user = request.user
        if user.groups.filter(name='Manager').exists() or user.is_superuser:
            return super().update(request, *args, **kwargs)
        elif user.groups.filter(name='Delivery Crew').exists():
            order = self.get_object()
            order.status = request.data.get('status', order.status)
            order.save()
            return Response({'message': 'Status updated'}, status=status.HTTP_200_OK)
        return Response(status=status.HTTP_403_FORBIDDEN)
        
    def destroy(self, request, *args, **kwargs):
        user = request.user
        if user.groups.filter(name='Manager').exists() or user.is_superuser:
            return super().destroy(request, *args, **kwargs)
        return Response(status=status.HTTP_403_FORBIDDEN)

#cart view
class CartView(generics.ListCreateAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        menuitem = serializer.validated_data['menuitem']
        quantity = serializer.validated_data['quantity']
        unit_price = menuitem.price
        price = quantity * unit_price
        serializer.save(user=self.request.user, unit_price=unit_price, price=price)

    def delete(self, request, *args, **kwargs):
        Cart.objects.filter(user=request.user).delete()
        return Response({'message': 'Cart empty'}, status=status.HTTP_204_NO_CONTENT)

#manager group views
class ManagerGroupView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser | IsManager]

    def get(self, request):
        managers = User.objects.filter(groups__name='Manager')
        return Response([{"id": u.id, "username": u.username} for u in managers])

    def post(self, request):
        username = request.data.get('username')
        if username:
            user = get_object_or_404(User, username=username)
            managers, created = Group.objects.get_or_create(name='Manager')
            managers.user_set.add(user)
            return Response({'message': 'User added to manager group'}, status=status.HTTP_201_CREATED)
        return Response({'error': 'username is required'}, status=status.HTTP_400_BAD_REQUEST)

class ManagerGroupRemoveView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser | IsManager]

    def delete(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        managers = Group.objects.get(name='Manager')
        managers.user_set.remove(user)
        return Response({'message': 'User removed from manager group'}, status=status.HTTP_200_OK)


#delivery_crew group views
class DeliveryCrewGroupView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser | IsManager]

    def get(self, request):
        delivery_crew = User.objects.filter(groups__name='Delivery Crew')
        return Response([{"id": u.id, "username": u.username} for u in delivery_crew])

    def post(self, request):
        username = request.data.get('username')
        if username:
            user = get_object_or_404(User, username=username)
            delivery_crew, created = Group.objects.get_or_create(name='Delivery Crew')
            delivery_crew.user_set.add(user)
            return Response({'message': 'User added to delivery crew'}, status=status.HTTP_201_CREATED)
        return Response({'error': 'username is required'}, status=status.HTTP_400_BAD_REQUEST)

class DeliveryCrewGroupRemoveView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser | IsManager]

    def delete(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        delivery_crew = Group.objects.get(name='Delivery Crew')
        delivery_crew.user_set.remove(user)
        return Response({'message': 'User removed from delivery crew'}, status=status.HTTP_200_OK)
