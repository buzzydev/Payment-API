from django.db import transaction
from django.shortcuts import render, get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import mixins, status
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from . import serializers, models
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet, ViewSet
from .permissions import IsAdmin
from rest_framework.filters import OrderingFilter, SearchFilter
# Create your views here.

class Register_API_View(APIView):
    permission_classes = [AllowAny]
    serializer_class = serializers.RegisterSerializer

    def post(self, request):
        data = request.data
        json_form = serializers.RegisterSerializer(data=data)
        if json_form.is_valid():
            user = json_form.save()
            refresh = RefreshToken.for_user(user=user)
            return Response(
                {
                    'user': {
                        'id': str(user.id),
                        'username': user.username,
                        'full_name': user.full_name,
                        'email': user.email,
                    },
                    'access_token': str(refresh.access_token),
                    'refresh_token': str(refresh),
                },
                status=status.HTTP_201_CREATED
            )
        else:
            return Response(
                json_form.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

class RegisterCardApi(ViewSet):
    serializer_class = serializers.CardSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request):
        new_card = serializers.CardSerializer(data=request.data)
        if new_card.is_valid():
            new_card.save(owner=request.user)
            return Response(
                new_card.data,
                status=status.HTTP_201_CREATED
            )
        return Response(
            new_card.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

class DeleteCardApi(ViewSet):
    permission_classes = [IsAuthenticated]

    def destroy(self, request, pk):
        card = get_object_or_404(models.Card, pk=pk, owner=request.user)
        card.delete()
        return Response(
            {"message": "Card deleted successfully"},
            status=status.HTTP_204_NO_CONTENT
        )

import random
    
class PayPaymentApi(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = serializers.PaymentSerializer

    def post(self, request):
        payment_serializer = self.serializer_class(data=request.data)

        if not payment_serializer.is_valid():
            return Response(
                payment_serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        amount = payment_serializer.validated_data["money"]
        card_number = payment_serializer.validated_data["card_number"]
        recipient_card_number = payment_serializer.validated_data["recipient_card_number"]

        sender_card = get_object_or_404(
            models.Card,
            card_number=card_number,
            owner=request.user
        )

        recipient_card = get_object_or_404(
            models.Card,
            card_number=recipient_card_number
        )

        if sender_card.balance < amount:
            return Response(
                {"error": "Mablag' yetarli emas."},
                status=status.HTTP_400_BAD_REQUEST
            )

        new_payment = models.Payment.objects.create(
            sender_card=sender_card,
            recipient_card=recipient_card,
            amount=amount,
            is_verified=False
        )

        code = str(random.randint(100000, 999999))

        models.OTP_codes.objects.create(
            user_id=request.user,
            phone_number=request.user.phone_number,
            code=code
        )

        return Response(
            {
                "message": "To'lovni tasdiqlash uchun OTP kod yuborildi.",
                "payment_id": new_payment.payment_id
            },
            status=status.HTTP_200_OK
        )

class VerifyPaymentApi(APIView):
    serializer_class = serializers.VerifyPaymentSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        code = serializer.validated_data["code"]
        payment_id = serializer.validated_data["payment_id"]

        otp_code = models.OTP_codes.objects.filter(
            user_id=request.user,
            code=code,
            is_used=False,
        ).first()

        

        if not otp_code:
            return Response(
                {"error": "Noto'g'ri kod yoki kod allaqachon ishlatilgan."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if otp_code.muddat_tekshirish:
            return Response(
                {"error": "Kod muddati tugagan."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        payment = get_object_or_404(
            models.Payment,
            payment_id=payment_id,
            sender_card__owner=request.user
        )

        if payment.is_verified:
            return Response(
                {"error": "Bu to'lov allaqachon tasdiqlangan."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        sender_card = payment.sender_card
        recipient_card = payment.recipient_card



        if sender_card.balance < payment.amount:
            return Response(
                {"error": "Mablag' yetarli emas."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        sender_card.balance -= payment.amount
        recipient_card.balance += payment.amount
        sender_card.save()
        recipient_card.save()

        payment.is_verified = True
        payment.save()

        otp_code.is_used = True
        otp_code.save()

        return Response(
            {"message": "To'lov muvaffaqiyatli amalga oshirildi."},
            status=status.HTTP_200_OK,
        )


class PaymentListApi(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        payments = models.Payment.objects.filter(
            sender_card__owner=request.user,
        ).select_related("recipient_card__owner")
        return Response(
            serializers.PaymentHistorySerializer(payments, many=True).data,
            status=status.HTTP_200_OK,
        )



class AdminCardListApi(ModelViewSet):
    queryset = models.Card.objects.all()
    serializer_class = serializers.CardSerializer
    permission_classes = [IsAdmin]
    filter_backends = [SearchFilter]
    search_fields = ['card_number', 'card_name']