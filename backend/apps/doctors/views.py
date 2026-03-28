"""
Views for doctors app.
"""

from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import IsAdminOrDoctor, IsAdminOrReadOnly

from .models import Doctor, DoctorSchedule, Specialization
from .serializers import (
    DoctorDetailSerializer,
    DoctorListSerializer,
    DoctorScheduleSerializer,
    SpecializationSerializer,
)


class SpecializationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing medical specializations."""

    queryset = Specialization.objects.all()
    serializer_class = SpecializationSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["is_active"]
    search_fields = ["name", "description"]
    ordering = ["name"]


class DoctorViewSet(viewsets.ModelViewSet):
    """ViewSet for managing doctors."""

    queryset = Doctor.objects.select_related("user", "specialization").all()
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["specialization", "department", "status"]
    search_fields = [
        "user__first_name", "user__last_name",
        "license_number", "specialization__name",
    ]
    ordering_fields = ["experience_years", "consultation_fee", "user__last_name"]
    ordering = ["user__last_name"]

    def get_serializer_class(self):
        if self.action == "list":
            return DoctorListSerializer
        return DoctorDetailSerializer

    @action(detail=True, methods=["get"])
    def schedule(self, request, pk=None):
        """Get the weekly schedule for a specific doctor."""
        doctor = self.get_object()
        schedules = doctor.schedules.filter(is_available=True)
        serializer = DoctorScheduleSerializer(schedules, many=True)
        return Response({"success": True, "data": serializer.data})

    @action(detail=True, methods=["get"])
    def available_slots(self, request, pk=None):
        """Get available appointment slots for a doctor on a given date."""
        from datetime import datetime, timedelta

        doctor = self.get_object()
        date_str = request.query_params.get("date")
        if not date_str:
            return Response(
                {"success": False, "message": "Date parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            return Response(
                {"success": False, "message": "Invalid date format. Use YYYY-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        day_of_week = target_date.weekday()
        try:
            schedule = doctor.schedules.get(
                day_of_week=day_of_week, is_available=True,
            )
        except DoctorSchedule.DoesNotExist:
            return Response({
                "success": True,
                "data": {"date": date_str, "slots": [], "message": "Doctor not available on this day."},
            })

        # Generate time slots
        slots = []
        current = datetime.combine(target_date, schedule.start_time)
        end = datetime.combine(target_date, schedule.end_time)
        slot_delta = timedelta(minutes=schedule.slot_duration)

        while current + slot_delta <= end:
            # Skip break period
            if schedule.break_start and schedule.break_end:
                brk_start = datetime.combine(target_date, schedule.break_start)
                brk_end = datetime.combine(target_date, schedule.break_end)
                if brk_start <= current < brk_end:
                    current = brk_end
                    continue

            slot_end = current + slot_delta
            slots.append({
                "start": current.strftime("%H:%M"),
                "end": slot_end.strftime("%H:%M"),
                "available": True,
            })
            current = slot_end

        # Mark booked slots
        from apps.appointments.models import Appointment

        booked = Appointment.objects.filter(
            doctor=doctor,
            appointment_date=target_date,
            status__in=["SCHEDULED", "CONFIRMED"],
        ).values_list("appointment_time", flat=True)

        booked_times = {t.strftime("%H:%M") for t in booked}
        for slot in slots:
            if slot["start"] in booked_times:
                slot["available"] = False

        return Response({
            "success": True,
            "data": {
                "date": date_str,
                "doctor": doctor.full_name,
                "location": schedule.location,
                "slots": slots,
            },
        })

    @action(detail=False, methods=["get"])
    def by_specialization(self, request):
        """List doctors grouped by specialization."""
        specializations = Specialization.objects.filter(is_active=True)
        result = []
        for spec in specializations:
            doctors = spec.doctors.filter(status=Doctor.Status.ACTIVE)
            if doctors.exists():
                result.append({
                    "specialization": spec.name,
                    "doctors": DoctorListSerializer(doctors, many=True).data,
                })
        return Response({"success": True, "data": result})

    @action(detail=False, methods=["get"])
    def statistics(self, request):
        """Get doctor-related statistics."""
        total = Doctor.objects.count()
        active = Doctor.objects.filter(status=Doctor.Status.ACTIVE).count()
        on_leave = Doctor.objects.filter(status=Doctor.Status.ON_LEAVE).count()
        by_department = (
            Doctor.objects.filter(status=Doctor.Status.ACTIVE)
            .values("department")
            .annotate(count=__import__("django").db.models.Count("id"))
        )
        return Response({
            "success": True,
            "data": {
                "total_doctors": total,
                "active_doctors": active,
                "on_leave": on_leave,
                "by_department": {
                    item["department"]: item["count"]
                    for item in by_department if item["department"]
                },
            },
        })


class DoctorScheduleViewSet(viewsets.ModelViewSet):
    """ViewSet for managing doctor schedules."""

    queryset = DoctorSchedule.objects.select_related("doctor", "doctor__user").all()
    serializer_class = DoctorScheduleSerializer
    permission_classes = [IsAdminOrDoctor]
    filterset_fields = ["doctor", "day_of_week", "is_available"]
    ordering = ["doctor", "day_of_week"]
