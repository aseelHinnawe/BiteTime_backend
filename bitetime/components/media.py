
from pathlib import Path
from uuid import uuid4

from common.services.minio import MinioService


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

        upload_url = MinioService.generate_presigned_upload_url(
            object_key=object_key,
            content_type=content_type,
        )

        return {
            'upload_url': upload_url,
            'object_key': object_key,
        }
