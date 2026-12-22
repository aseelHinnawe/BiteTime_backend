from rest_framework import serializers

from bitetime.models import User


class ChefAvatarSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ['avatar']

    def update(self, instance, validated_data):
        old_avatar_name = instance.avatar.name if instance.avatar else None

        instance = super().update(instance, validated_data)

        new_avatar_name = instance.avatar.name if instance.avatar else None

        if old_avatar_name and old_avatar_name != new_avatar_name:
            instance.avatar.storage.delete(old_avatar_name)

        return instance


class ChangeUserRoleSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ['role']

    def validate_role(self, value):
        if value not in User.Role.values:
            raise serializers.ValidationError(
                'Invalid user role.'
            )

        return value