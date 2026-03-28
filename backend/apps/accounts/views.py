"""
Views for accounts app.
"""

from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import DoctorProfile, NurseProfile, PatientProfile, StaffRole
from .permissions import IsAdmin, IsAdminOrReadOnly
from .serializers import (
    ChangePasswordSerializer,
    DoctorProfileSerializer,
    NurseProfileSerializer,
    PatientProfileSerializer,
    StaffRoleSerializer,
    UserCreateSerializer,
    UserSerializer,
    UserUpdateSerializer,
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """Register a new user account."""

    serializer_class = UserCreateSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                "success": True,
                "message": "Account created successfully.",
                "data": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class UserProfileView(generics.RetrieveUpdateAPIView):
    """Retrieve or update the current user's profile."""

    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return UserUpdateSerializer
        return UserSerializer

    def get_object(self):
        return self.request.user

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {
                "success": True,
                "message": "Profile updated successfully.",
                "data": UserSerializer(instance).data,
            }
        )


class ChangePasswordView(generics.GenericAPIView):
    """Change the current user's password."""

    serializer_class = ChangePasswordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save()
        return Response(
            {"success": True, "message": "Password changed successfully."},
            status=status.HTTP_200_OK,
        )


class UserViewSet(viewsets.ModelViewSet):
    """Admin viewset for managing all users."""

    queryset = User.objects.all()
    permission_classes = [IsAdmin]
    filterset_fields = ["role", "is_active", "gender"]
    search_fields = ["email", "first_name", "last_name", "phone"]
    ordering_fields = ["created_at", "last_name", "email"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        if self.action in ("update", "partial_update"):
            return UserUpdateSerializer
        return UserSerializer

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        user.is_active = False
        user.save()
        return Response(
            {"success": True, "message": "User deactivated successfully."},
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"])
    def doctors(self, request):
        """List all doctors."""
        doctors = User.objects.filter(role=User.Role.DOCTOR, is_active=True)
        page = self.paginate_queryset(doctors)
        if page is not None:
            serializer = UserSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = UserSerializer(doctors, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def nurses(self, request):
        """List all nurses."""
        nurses = User.objects.filter(role=User.Role.NURSE, is_active=True)
        serializer = UserSerializer(nurses, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def staff_summary(self, request):
        """Get staff count by role."""
        summary = {}
        for role_choice in User.Role.choices:
            role_key, role_label = role_choice
            summary[role_key] = User.objects.filter(role=role_key, is_active=True).count()
        return Response({"success": True, "data": summary})


class DoctorProfileViewSet(viewsets.ModelViewSet):
    """Manage doctor profiles."""

    queryset = DoctorProfile.objects.select_related("user").all()
    serializer_class = DoctorProfileSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["specialization", "department", "is_available"]
    search_fields = ["user__first_name", "user__last_name", "specialization"]
    ordering_fields = ["experience_years", "consultation_fee"]


class NurseProfileViewSet(viewsets.ModelViewSet):
    """Manage nurse profiles."""

    queryset = NurseProfile.objects.select_related("user").all()
    serializer_class = NurseProfileSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["department", "shift"]
    search_fields = ["user__first_name", "user__last_name"]


class PatientProfileViewSet(viewsets.ModelViewSet):
    """Manage patient profiles."""

    queryset = PatientProfile.objects.select_related("user").all()
    serializer_class = PatientProfileSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["user__first_name", "user__last_name", "user__email"]


class StaffRoleViewSet(viewsets.ModelViewSet):
    """Manage staff role assignments."""

    queryset = StaffRole.objects.select_related("user").all()
    serializer_class = StaffRoleSerializer
    permission_classes = [IsAdmin]
    filterset_fields = ["role_name", "department", "is_primary"]
