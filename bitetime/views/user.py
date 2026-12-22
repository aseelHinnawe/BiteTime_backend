from rest_framework.generics import GenericAPIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status

from bitetime.serializers.user import ChefAvatarSerializer
from bitetime.permissions.role_permissions import IsChef


class ChefAvatarUpdateView(GenericAPIView):
    serializer_class = ChefAvatarSerializer
    parser_classes = [MultiPartParser, FormParser]
    permission_classes = [IsChef]

    def patch(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            request.user,
            data=request.data,
            partial=True
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )