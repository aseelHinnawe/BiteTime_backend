
from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from bitetime.components.media import MediaComponent
from bitetime.permissions.role_permissions import IsAdmin
from bitetime.serializers.media import MediaPresignedURLSerializer, CompleteUploadSerializer


class MediaPresignedURLView(APIView):
    permission_classes = [IsAdmin]

    @extend_schema(
        request=MediaPresignedURLSerializer,
        responses={200: None},
    )
    def post(self, request):
        serializer = MediaPresignedURLSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        file_name = serializer.validated_data['file_name']
        content_type = serializer.validated_data['content_type']

        result = MediaComponent.generate_presigned_upload(
            file_name=file_name,
            content_type=content_type,
        )

        return Response(
            {
                **result,
                'method': 'PUT',
                'expires_in': settings.MINIO_PRESIGNED_URL_EXPIRY,
                'headers': {
                    'Content-Type': content_type,
                },
            },
            status=status.HTTP_200_OK,
        )


class CompleteUploadView(APIView):
    permission_classes = [IsAdmin]

    @extend_schema(
        request=CompleteUploadSerializer,
        responses={200: None},
    )
    def post(self, request):
        serializer = CompleteUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        object_key = serializer.validated_data['object_key']

        MediaComponent.complete_upload(object_key)

        return Response(
            {'message': 'File uploaded successfully.'},
            status=status.HTTP_200_OK,
        )