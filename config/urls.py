from django.urls import path, include
from . import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register("card/register", views.RegisterCardApi, basename="registercard"),
router.register("card/delete", views.DeleteCardApi, basename="deletecard")
router.register("admin/card", views.AdminCardListApi, basename="admincardlist")


urlpatterns = [

    path('register/', views.Register_API_View.as_view()),
    path('verify-otp/', views.VerifyPaymentApi.as_view(), name='verifyotp'),
    path('card/payment/', views.PayPaymentApi.as_view(), name='cardpayment'),
    path('card/payment-list/', views.PaymentListApi.as_view(), name='paymentlist'),
    path('', include(router.urls))

]