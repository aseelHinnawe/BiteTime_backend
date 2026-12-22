
from pathlib import Path
from uuid import uuid4

from common.services.storage import StorageService
from bitetime.models import PresignedUpload
from django.utils import timezone
from datetime import timedelta
from django.conf import settings
from rest_framework.exceptions import ValidationError


class MediaComponent:

    @staticmethod
    def generate_presigned_upload(file_name, content_type):
        extension = Path(file_name).suffix.lower()

        folder = (
            'videos'
            if content_type.startswith('video/')
            else 'documents'
        )

        object_key = f'{folder}/{uuid4().hex}{extension}'

        upload_url = StorageService.generate_presigned_upload_url(
            object_key=object_key,
            content_type=content_type,
        )

        PresignedUpload.objects.create(
            object_key=object_key,
            content_type=content_type,
            expires_at=timezone.now() + timedelta(
                seconds=settings.MINIO_PRESIGNED_URL_EXPIRY
            ),
        )

        return {
            'upload_url': upload_url,
            'object_key': object_key,
        }

    @staticmethod
    def complete_upload(object_key):
        try:
            upload = PresignedUpload.objects.get(
                object_key=object_key,
                status=PresignedUpload.Status.PENDING,
            )
        except PresignedUpload.DoesNotExist:
            raise ValidationError('Invalid or already completed upload.')

        if not StorageService.check_object_exists(object_key):
            raise ValidationError('File was not found in MinIO.')

        upload.status = PresignedUpload.Status.COMPLETED
        upload.save(update_fields=['status'])

    @staticmethod
    def cleanup_expired_uploads():
        expired_uploads = PresignedUpload.objects.filter(
            status=PresignedUpload.Status.PENDING,
            expires_at__lt=timezone.now(),
        )

        deleted_records = 0
        completed_uploads = 0

        for upload in expired_uploads:
            if StorageService.check_object_exists(upload.object_key):
                upload.status = PresignedUpload.Status.COMPLETED
                upload.save(update_fields=['status'])
                completed_uploads += 1
            else:
                upload.delete()
                deleted_records += 1

        return {
            'deleted_records': deleted_records,
            'completed_uploads': completed_uploads,
        }