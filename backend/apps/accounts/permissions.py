"""
Custom permissions for MediCore HMS.
"""

from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Allow access only to admin users."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_admin


class IsDoctor(BasePermission):
    """Allow access only to doctors."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_doctor


class IsNurse(BasePermission):
    """Allow access only to nurses."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_nurse


class IsReceptionist(BasePermission):
    """Allow access only to receptionists."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_receptionist


class IsLabTech(BasePermission):
    """Allow access only to lab technicians."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_lab_tech


class IsPharmacist(BasePermission):
    """Allow access only to pharmacists."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_pharmacist


class IsPatient(BasePermission):
    """Allow access only to patients."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_patient_role


class IsAdminOrDoctor(BasePermission):
    """Allow access to admins or doctors."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_admin or request.user.is_doctor
        )


class IsAdminOrReadOnly(BasePermission):
    """Allow full access to admins, read-only to others."""

    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return request.user.is_authenticated
        return request.user.is_authenticated and request.user.is_admin


class IsMedicalStaff(BasePermission):
    """Allow access to doctors, nurses, and admins."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in (
            "ADMIN", "DOCTOR", "NURSE",
        )


class IsClinicalStaff(BasePermission):
    """Allow access to clinical staff (doctors, nurses, lab techs)."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in (
            "ADMIN", "DOCTOR", "NURSE", "LAB_TECH",
        )


class IsBillingStaff(BasePermission):
    """Allow access to billing-related staff."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in (
            "ADMIN", "RECEPTIONIST",
        )


class IsOwnerOrAdmin(BasePermission):
    """Allow access if user is the owner of the resource or admin."""

    def has_object_permission(self, request, view, obj):
        if request.user.is_admin:
            return True
        if hasattr(obj, "user"):
            return obj.user == request.user
        if hasattr(obj, "patient") and hasattr(obj.patient, "user"):
            return obj.patient.user == request.user
        return False


class CanManagePatients(BasePermission):
    """Allow access to staff who can manage patients."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in (
            "ADMIN", "DOCTOR", "NURSE", "RECEPTIONIST",
        )


class CanManageAppointments(BasePermission):
    """Allow access to staff who can manage appointments."""

    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return request.user.is_authenticated
        return request.user.is_authenticated and request.user.role in (
            "ADMIN", "DOCTOR", "RECEPTIONIST",
        )


class CanManagePharmacy(BasePermission):
    """Allow access to pharmacy staff."""

    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return request.user.is_authenticated and request.user.role in (
                "ADMIN", "DOCTOR", "NURSE", "PHARMACIST",
            )
        return request.user.is_authenticated and request.user.role in (
            "ADMIN", "PHARMACIST",
        )


class CanManageLab(BasePermission):
    """Allow access to laboratory staff."""

    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return request.user.is_authenticated and request.user.role in (
                "ADMIN", "DOCTOR", "NURSE", "LAB_TECH",
            )
        return request.user.is_authenticated and request.user.role in (
            "ADMIN", "DOCTOR", "LAB_TECH",
        )
