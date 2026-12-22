
from rest_framework import serializers


ALLOWED_FILE_TYPES = {
    'video/mp4': ['.mp4'],
    'video/webm': ['.webm'],
    'application/pdf': ['.pdf'],
}


class MediaPresignedURLSerializer(serializers.Serializer):
    file_name = serializers.CharField(max_length=255)
    content_type = serializers.ChoiceField(
        choices=list(ALLOWED_FILE_TYPES.keys())
    )

    def validate_file_name(self, value):
        if '/' in value or '\\' in value:
            raise serializers.ValidationError(
                'File name must not contain a directory path.'
            )

        if value in ['.', '..']:
            raise serializers.ValidationError('Invalid file name.')

        return value

    def validate(self, attrs):
        file_name = attrs['file_name']
        content_type = attrs['content_type']

        allowed_extensions = ALLOWED_FILE_TYPES[content_type]

        extension = '.' + file_name.rsplit('.', 1)[-1].lower() \
            if '.' in file_name else ''

        if extension not in allowed_extensions:
            raise serializers.ValidationError({
                'file_name': 'File extension does not match the content type.'
            })

        return attrs


class CompleteUploadSerializer(serializers.Serializer):
    object_key = serializers.CharField(max_length=500)

    def validate_object_key(self, value):
        if value.startswith('/') or '..' in value.split('/'):
            raise serializers.ValidationError('Invalid object key.')

        return value