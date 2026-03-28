"""
URL configuration for accounts app.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ChangePasswordView,
    DoctorProfileViewSet,
    NurseProfileViewSet,
    PatientProfileViewSet,
    RegisterView,
    StaffRoleViewSet,
    UserProfileView,
    UserViewSet,
)

router = DefaultRouter()
router.register(r"users", UserViewSet, basename="user")
router.register(r"doctor-profiles", DoctorProfileViewSet, basename="doctor-profile")
router.register(r"nurse-profiles", NurseProfileViewSet, basename="nurse-profile")
router.register(r"patient-profiles", PatientProfileViewSet, basename="patient-profile")
router.register(r"staff-roles", StaffRoleViewSet, basename="staff-role")

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("profile/", UserProfileView.as_view(), name="user-profile"),
    path("change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("", include(router.urls)),
]
