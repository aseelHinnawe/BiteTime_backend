from rest_framework.generics import UpdateAPIView

from bitetime.models import User
from bitetime.permissions.role_permissions import IsAdmin
from bitetime.serializers.user import ChangeUserRoleSerializer


class ChangeUserRoleView(UpdateAPIView):
    queryset = User.objects.all()
    serializer_class = ChangeUserRoleSerializer
    permission_classes = [IsAdmin]
    http_method_names = ['patch', 'options', 'head']