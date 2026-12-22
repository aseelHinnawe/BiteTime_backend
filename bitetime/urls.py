
from django.urls import path
from bitetime.views.auth import RegisterView, LoginView
from bitetime.views.user import ChefAvatarUpdateView
from rest_framework_simplejwt.views import TokenRefreshView
from bitetime.views.menu_item import (
    MenuItemListView,
    MenuItemCreateView,
    MenuItemThumbnailUpdateView,
)
from bitetime.views.order import (
    OrderCreateView,
    QueueOrderView,
    StartPreparationView,
    MarkOrderReadyView,
    ServeOrderView
)
from bitetime.views.media import MediaPresignedURLView, CompleteUploadView
from bitetime.views.admin import ChangeUserRoleView


urlpatterns = [
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('menu/', MenuItemListView.as_view(), name='menu-list'),
    path('menu/create/', MenuItemCreateView.as_view(), name='menu-create'),
    path('menu/<int:pk>/thumbnail/',MenuItemThumbnailUpdateView.as_view(),name='menu-thumbnail-update'),
    path('orders/', OrderCreateView.as_view(), name='order-create'), 
    path('orders/<int:pk>/queue/',QueueOrderView.as_view(),name='order-queue'),  
    path('orders/<int:pk>/start-prep/',StartPreparationView.as_view(),name='order-start-prep'),
    path('orders/<int:pk>/mark-ready/',MarkOrderReadyView.as_view(),name='order-mark-ready'),
    path('orders/<int:pk>/serve/',ServeOrderView.as_view(),name='order-serve'),
    path('profile/avatar/',ChefAvatarUpdateView.as_view(),name='chef-avatar-update'),
    path('media/presigned-url/',MediaPresignedURLView.as_view(),name='media-presigned-url'),
    path('media/complete-upload/',CompleteUploadView.as_view(),name='media-complete-upload',),
    path('admin/users/<int:pk>/role/',ChangeUserRoleView.as_view(),name='change-user-role'),
]

