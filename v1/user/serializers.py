from typing import Any

from rest_framework import serializers
from .models import User
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs: dict[str, Any]) -> dict[str, str]:
        res = super().validate(attrs)
        res['phone'] = self.user.phone
        return res

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'first_name', 'phone')


class UserRegisterSerializer(serializers.ModelSerializer):
    reply_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('id', 'first_name', 'last_name', 'phone', 'password', 'reply_password')

        # extra_kwargs = {"password": {"write_only": True}}

    def validate(self, attrs):
        phone = attrs['phone']
        user = self.Meta.model.objects.filter(phone=phone).first()
        if user:
            raise serializers.ValidationError("Siz allaqachon ro'yxatdan o'tgansiz!")
        password = attrs['password']
        if len(password) < 5:
            raise serializers.ValidationError("Parol 8 ta belgidan kam bo'lmasligi kerak")
        reply_password = attrs.pop('reply_password')
        if password != reply_password:
            raise serializers.ValidationError("Parollar mos kelmadi!")
        return super().validate(attrs)

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


