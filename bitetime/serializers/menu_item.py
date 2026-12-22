from rest_framework import serializers
from bitetime.models import MenuItem


class MenuItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = MenuItem
        fields = [
            'id',
            'name',
            'price',
            'estimated_prep_minutes',
            'is_available',
            'allergen_tags',
            'thumbnail',
        ]
        read_only_fields = ['id']

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Price must be greater than zero."
            )

        return value

    def validate_estimated_prep_minutes(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Preparation time must be greater than zero."
            )

        return value


class MenuItemThumbnailSerializer(serializers.ModelSerializer):

    class Meta:
        model = MenuItem
        fields = ['thumbnail']

    def update(self, instance, validated_data):
        old_thumbnail_name = instance.thumbnail.name if instance.thumbnail else None

        instance = super().update(instance, validated_data)

        new_thumbnail_name = instance.thumbnail.name if instance.thumbnail else None

        if old_thumbnail_name and old_thumbnail_name != new_thumbnail_name:
            instance.thumbnail.storage.delete(old_thumbnail_name)

        return instance
    