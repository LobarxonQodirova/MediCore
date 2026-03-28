"""
URL configuration for billing app.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import InsuranceClaimViewSet, InvoiceViewSet, PaymentViewSet

router = DefaultRouter()
router.register(r"payments", PaymentViewSet, basename="payment")
router.register(r"claims", InsuranceClaimViewSet, basename="insurance-claim")
router.register(r"", InvoiceViewSet, basename="invoice")

urlpatterns = [
    path("", include(router.urls)),
]
