
from django.urls import path
from bitetime.views.auth import RegisterView, LoginView
from rest_framework_simplejwt.views import TokenRefreshView
from bitetime.views.menu_item import MenuItemListView
from bitetime.views.order import (
    OrderCreateView,
    QueueOrderView,
    StartPreparationView,
    MarkOrderReadyView,
    ServeOrderView
)

urlpatterns = [
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('menu/', MenuItemListView.as_view(), name='menu-list'),
    path('orders/', OrderCreateView.as_view(), name='order-create'), 
    path('orders/<int:pk>/queue/',QueueOrderView.as_view(),name='order-queue'),  
    path('orders/<int:pk>/start-prep/',StartPreparationView.as_view(),name='order-start-prep'),
    path('orders/<int:pk>/mark-ready/',MarkOrderReadyView.as_view(),name='order-mark-ready'),
    path('orders/<int:pk>/serve/',ServeOrderView.as_view(),name='order-serve'),
]

