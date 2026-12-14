from rest_framework.generics import CreateAPIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from bitetime.serializers.order import (OrderCreateSerializer,OrderSerializer,OrderStatusSerializer)
from bitetime.permissions.role_permissions import IsCustomer, IsWaiter, IsChef
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from bitetime.models import Order
from bitetime.components.order import OrderComponent


class OrderCreateView(CreateAPIView):

    serializer_class = OrderCreateSerializer
    permission_classes = [IsAuthenticated, IsCustomer]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order = serializer.save()

        response_serializer = OrderSerializer(order)

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )


class QueueOrderView(APIView):

    permission_classes = [IsAuthenticated, IsWaiter]

    def patch(self, request, pk):

        order = get_object_or_404(Order, pk=pk)

        updated_order = OrderComponent.transition_order_status(
            order_id=order.id,
            new_status=Order.Status.QUEUED,
            actor=request.user
        )

        serializer = OrderStatusSerializer(updated_order)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


class StartPreparationView(APIView):

    permission_classes = [IsAuthenticated, IsChef]

    def patch(self, request, pk):

        order = get_object_or_404(Order, pk=pk)

        updated_order = OrderComponent.start_preparation(
            order_id=order.id,
            chef=request.user
        )

        serializer = OrderStatusSerializer(updated_order)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


class MarkOrderReadyView(APIView):

    permission_classes = [IsAuthenticated, IsChef]

    def patch(self, request, pk):

        order = get_object_or_404(Order, pk=pk)

        updated_order = OrderComponent.mark_order_ready(
            order_id=order.id,
            chef=request.user
        )

        serializer = OrderStatusSerializer(updated_order)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )



class ServeOrderView(APIView):

    permission_classes = [IsAuthenticated, IsWaiter]

    def patch(self, request, pk):

        order = get_object_or_404(Order, pk=pk)

        updated_order = OrderComponent.transition_order_status(
            order_id=order.id,
            new_status=Order.Status.SERVED,
            actor=request.user
        )

        serializer = OrderStatusSerializer(updated_order)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
