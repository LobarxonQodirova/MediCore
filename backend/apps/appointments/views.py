"""
Views for appointments app.
"""

from datetime import timedelta

from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import CanManageAppointments

from .models import Appointment, AppointmentSlot, Cancellation
from .serializers import (
    AppointmentCreateSerializer,
    AppointmentDetailSerializer,
    AppointmentListSerializer,
    AppointmentSlotSerializer,
    CancellationSerializer,
)


class AppointmentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing appointments."""

    queryset = Appointment.objects.select_related(
        "patient", "doctor", "doctor__user", "doctor__specialization", "created_by",
    ).all()
    permission_classes = [CanManageAppointments]
    filterset_fields = [
        "patient", "doctor", "status",
        "appointment_type", "priority", "appointment_date",
    ]
    search_fields = [
        "patient__first_name", "patient__last_name", "patient__mrn",
        "doctor__user__first_name", "doctor__user__last_name",
        "reason",
    ]
    ordering_fields = ["appointment_date", "appointment_time", "priority", "status"]
    ordering = ["appointment_date", "appointment_time"]

    def get_serializer_class(self):
        if self.action == "list":
            return AppointmentListSerializer
        if self.action == "create":
            return AppointmentCreateSerializer
        return AppointmentDetailSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        appointment = serializer.save()
        return Response(
            {
                "success": True,
                "message": "Appointment booked successfully.",
                "data": AppointmentDetailSerializer(appointment).data,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"])
    def confirm(self, request, pk=None):
        """Confirm a scheduled appointment."""
        appointment = self.get_object()
        if appointment.status != Appointment.Status.SCHEDULED:
            return Response(
                {"success": False, "message": "Only scheduled appointments can be confirmed."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        appointment.status = Appointment.Status.CONFIRMED
        appointment.save()
        return Response(
            {"success": True, "message": "Appointment confirmed.", "data": AppointmentDetailSerializer(appointment).data}
        )

    @action(detail=True, methods=["post"])
    def check_in(self, request, pk=None):
        """Check in a patient for their appointment."""
        appointment = self.get_object()
        if appointment.status not in (Appointment.Status.SCHEDULED, Appointment.Status.CONFIRMED):
            return Response(
                {"success": False, "message": "Appointment cannot be checked in with current status."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        appointment.status = Appointment.Status.CHECKED_IN
        appointment.checked_in_at = timezone.now()
        appointment.save()
        return Response(
            {"success": True, "message": "Patient checked in.", "data": AppointmentDetailSerializer(appointment).data}
        )

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        """Mark appointment as in progress."""
        appointment = self.get_object()
        if appointment.status != Appointment.Status.CHECKED_IN:
            return Response(
                {"success": False, "message": "Patient must be checked in first."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        appointment.status = Appointment.Status.IN_PROGRESS
        appointment.started_at = timezone.now()
        appointment.save()
        return Response(
            {"success": True, "message": "Appointment started.", "data": AppointmentDetailSerializer(appointment).data}
        )

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        """Complete an appointment with optional notes and diagnosis."""
        appointment = self.get_object()
        if appointment.status != Appointment.Status.IN_PROGRESS:
            return Response(
                {"success": False, "message": "Appointment must be in progress to complete."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        appointment.status = Appointment.Status.COMPLETED
        appointment.completed_at = timezone.now()
        appointment.notes = request.data.get("notes", appointment.notes)
        appointment.diagnosis_summary = request.data.get("diagnosis_summary", appointment.diagnosis_summary)
        appointment.follow_up_required = request.data.get("follow_up_required", False)
        appointment.follow_up_date = request.data.get("follow_up_date")
        appointment.save()
        return Response(
            {"success": True, "message": "Appointment completed.", "data": AppointmentDetailSerializer(appointment).data}
        )

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        """Cancel an appointment with a reason."""
        appointment = self.get_object()
        if appointment.status in (Appointment.Status.COMPLETED, Appointment.Status.CANCELLED):
            return Response(
                {"success": False, "message": "This appointment cannot be cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        reason = request.data.get("reason", "")
        if not reason:
            return Response(
                {"success": False, "message": "Cancellation reason is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        appointment.status = Appointment.Status.CANCELLED
        appointment.save()

        # Release the slot if one was assigned
        if appointment.slot:
            appointment.slot.is_available = True
            appointment.slot.save()

        Cancellation.objects.create(
            appointment=appointment,
            cancelled_by_role=(
                Cancellation.CancelledBy.DOCTOR if request.user.is_doctor
                else Cancellation.CancelledBy.ADMIN
                if request.user.is_admin
                else Cancellation.CancelledBy.PATIENT
            ),
            cancelled_by_user=request.user,
            reason=reason,
        )
        return Response(
            {"success": True, "message": "Appointment cancelled.", "data": AppointmentDetailSerializer(appointment).data}
        )

    @action(detail=True, methods=["post"])
    def no_show(self, request, pk=None):
        """Mark a patient as no-show for their appointment."""
        appointment = self.get_object()
        if appointment.status not in (
            Appointment.Status.SCHEDULED,
            Appointment.Status.CONFIRMED,
        ):
            return Response(
                {"success": False, "message": "Cannot mark as no-show with current status."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        appointment.status = Appointment.Status.NO_SHOW
        appointment.save()
        return Response(
            {"success": True, "message": "Marked as no-show.", "data": AppointmentDetailSerializer(appointment).data}
        )

    @action(detail=False, methods=["get"])
    def today(self, request):
        """Get all appointments for today."""
        today = timezone.now().date()
        appointments = self.get_queryset().filter(appointment_date=today)
        doctor_id = request.query_params.get("doctor")
        if doctor_id:
            appointments = appointments.filter(doctor_id=doctor_id)
        serializer = AppointmentListSerializer(appointments, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=False, methods=["get"])
    def upcoming(self, request):
        """Get upcoming appointments (next 7 days)."""
        today = timezone.now().date()
        end_date = today + timedelta(days=7)
        appointments = self.get_queryset().filter(
            appointment_date__range=[today, end_date],
            status__in=[Appointment.Status.SCHEDULED, Appointment.Status.CONFIRMED],
        )
        serializer = AppointmentListSerializer(appointments, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=False, methods=["get"])
    def statistics(self, request):
        """Get appointment statistics."""
        today = timezone.now().date()
        total_today = Appointment.objects.filter(appointment_date=today).count()
        completed_today = Appointment.objects.filter(
            appointment_date=today, status=Appointment.Status.COMPLETED,
        ).count()
        by_status = (
            Appointment.objects.filter(appointment_date=today)
            .values("status")
            .annotate(count=Count("id"))
        )
        return Response({
            "success": True,
            "data": {
                "total_today": total_today,
                "completed_today": completed_today,
                "by_status": {item["status"]: item["count"] for item in by_status},
            },
        })


class AppointmentSlotViewSet(viewsets.ModelViewSet):
    """ViewSet for managing appointment slots."""

    queryset = AppointmentSlot.objects.select_related("doctor", "doctor__user").all()
    serializer_class = AppointmentSlotSerializer
    permission_classes = [CanManageAppointments]
    filterset_fields = ["doctor", "date", "is_available", "is_blocked"]
    ordering = ["date", "start_time"]
