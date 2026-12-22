from rest_framework.generics import ListAPIView, CreateAPIView, GenericAPIView
from rest_framework.parsers import MultiPartParser, FormParser
from bitetime.models import MenuItem
from bitetime.serializers.menu_item import MenuItemSerializer, MenuItemThumbnailSerializer
from bitetime.permissions.role_permissions import IsAdmin
from rest_framework.response import Response
from rest_framework import status


class MenuItemListView(ListAPIView):

    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer


class MenuItemCreateView(CreateAPIView):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    parser_classes = [MultiPartParser, FormParser]
    permission_classes = [IsAdmin]


class MenuItemThumbnailUpdateView(GenericAPIView):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemThumbnailSerializer
    parser_classes = [MultiPartParser, FormParser]
    permission_classes = [IsAdmin]

    def patch(self, request, *args, **kwargs):
        menu_item = self.get_object()

        serializer = self.get_serializer(
            menu_item,
            data=request.data,
            partial=True
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data, status=status.HTTP_200_OK)