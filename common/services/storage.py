
import boto3
from botocore.config import Config
from django.conf import settings
from botocore.exceptions import ClientError



class StorageService:

    @staticmethod
    def get_client():
        return boto3.client(
            's3',
            endpoint_url=settings.MINIO_ENDPOINT_URL,
            aws_access_key_id=settings.MINIO_ACCESS_KEY,
            aws_secret_access_key=settings.MINIO_SECRET_KEY,
            region_name=settings.MINIO_REGION,
            config=Config(
                signature_version='s3v4',
                s3={'addressing_style': 'path'},
            ),
        )

    @staticmethod
    def generate_presigned_upload_url(object_key, content_type):
        client = StorageService.get_client()

        return client.generate_presigned_url(
            ClientMethod='put_object',
            Params={
                'Bucket': settings.MINIO_BUCKET_NAME,
                'Key': object_key,
                'ContentType': content_type,
            },
            ExpiresIn=settings.MINIO_PRESIGNED_URL_EXPIRY,
        )

    @staticmethod
    def check_object_exists(object_key):
        client = StorageService.get_client()

        try:
            client.head_object(
                Bucket=settings.MINIO_BUCKET_NAME,
                Key=object_key,
            )
            return True

        except ClientError as error:
            if error.response['Error']['Code'] in ['404', 'NoSuchKey', 'NotFound']:
                return False

            raise

    @staticmethod
    def delete_object(object_key):
        client = StorageService.get_client()

        client.delete_object(
            Bucket=settings.MINIO_BUCKET_NAME,
            Key=object_key,
        )