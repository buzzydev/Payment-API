from decimal import Decimal

from rest_framework import serializers
from . import models
from .models import User

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "username",
            "phone_number",
            "full_name",
            "password",
            "confirm_password",
        ]

    def validate_username(self, value):
        check = User.objects.filter(username=value).first()
        uzunligi = len(value)
        if check:
            raise serializers.ValidationError(
                detail="Username allaqachon band!"
            )
        elif uzunligi < 5:
            raise serializers.ValidationError(
                detail="Username 5 ta harfdan kam bo`lmasligi lozim"
            )
        return value

    def validate_email(self, value):
        check = User.objects.filter(email=value).first()
        if check:
            raise serializers.ValidationError(
                detail="Email allaqachon ishlatilgan"
            )
        return value

    def validate(self, data):
        if data.get("password") != data.get("confirm_password"):
            raise serializers.ValidationError(
                {"confirm_password": "Parollar mos emas"}
            )
        return data

    def create(self, validated_data):
        validated_data.pop("confirm_password")
        return User.objects.create_user(**validated_data)

class CardSerializer(serializers.ModelSerializer):
    owner = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = models.Card
        fields = '__all__'

class PaymentSerializer(serializers.ModelSerializer):
    card_number = serializers.CharField(
        max_length=16,
        write_only=True
    )

    recipient_card_number = serializers.CharField(
        max_length=16,
        write_only=True
    )

    money = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.01")
    )

    class Meta:
        model = models.Payment
        fields = [
            "card_number",
            "recipient_card_number",
            "money",
        ]

class VerifyPaymentSerializer(serializers.Serializer):
    code = serializers.CharField(
        max_length=6,
        min_length=6
    )

    payment_id = serializers.UUIDField()



class PaymentHistorySerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Payment
        fields = ['sender_card', 'recipient_card', 'amount', 'created_at']