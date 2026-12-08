from rest_framework.generics import ListAPIView
from bitetime.models import MenuItem
from bitetime.serializers.menu_item import MenuItemSerializer


class MenuItemListView(ListAPIView):

    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer