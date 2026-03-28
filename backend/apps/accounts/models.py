"""
User and profile models for MediCore HMS.
"""

import uuid

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """Custom user manager supporting email-based authentication."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email address is required.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", User.Role.ADMIN)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Custom user model with role-based access control."""

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Administrator"
        DOCTOR = "DOCTOR", "Doctor"
        NURSE = "NURSE", "Nurse"
        RECEPTIONIST = "RECEPTIONIST", "Receptionist"
        LAB_TECH = "LAB_TECH", "Lab Technician"
        PHARMACIST = "PHARMACIST", "Pharmacist"
        PATIENT = "PATIENT", "Patient"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = None  # Remove username field, use email instead
    email = models.EmailField("Email Address", unique=True, db_index=True)
    first_name = models.CharField("First Name", max_length=150)
    last_name = models.CharField("Last Name", max_length=150)
    role = models.CharField("Role", max_length=20, choices=Role.choices, default=Role.PATIENT)
    phone = models.CharField("Phone Number", max_length=20, blank=True)
    date_of_birth = models.DateField("Date of Birth", null=True, blank=True)
    gender = models.CharField(
        "Gender",
        max_length=10,
        choices=[("M", "Male"), ("F", "Female"), ("O", "Other")],
        blank=True,
    )
    address = models.TextField("Address", blank=True)
    profile_picture = models.ImageField(
        "Profile Picture", upload_to="profiles/", null=True, blank=True
    )
    is_active = models.BooleanField("Active", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    @property
    def is_doctor(self):
        return self.role == self.Role.DOCTOR

    @property
    def is_nurse(self):
        return self.role == self.Role.NURSE

    @property
    def is_receptionist(self):
        return self.role == self.Role.RECEPTIONIST

    @property
    def is_lab_tech(self):
        return self.role == self.Role.LAB_TECH

    @property
    def is_pharmacist(self):
        return self.role == self.Role.PHARMACIST

    @property
    def is_patient_role(self):
        return self.role == self.Role.PATIENT


class StaffRole(models.Model):
    """Additional staff role assignments for users with multiple responsibilities."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="staff_roles")
    role_name = models.CharField(max_length=100)
    department = models.CharField(max_length=100, blank=True)
    is_primary = models.BooleanField(default=False)
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Staff Role"
        verbose_name_plural = "Staff Roles"
        unique_together = ["user", "role_name"]

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.role_name}"


class DoctorProfile(models.Model):
    """Extended profile for doctors with specialization and license info."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="doctor_profile")
    specialization = models.CharField("Specialization", max_length=200)
    license_number = models.CharField("License Number", max_length=50, unique=True)
    qualification = models.CharField("Qualification", max_length=300)
    experience_years = models.PositiveIntegerField("Years of Experience", default=0)
    department = models.CharField("Department", max_length=100, blank=True)
    consultation_fee = models.DecimalField(
        "Consultation Fee", max_digits=10, decimal_places=2, default=0
    )
    bio = models.TextField("Biography", blank=True)
    is_available = models.BooleanField("Currently Available", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Doctor Profile"
        verbose_name_plural = "Doctor Profiles"

    def __str__(self):
        return f"Dr. {self.user.get_full_name()} - {self.specialization}"


class NurseProfile(models.Model):
    """Extended profile for nurses."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="nurse_profile")
    license_number = models.CharField("License Number", max_length=50, unique=True)
    specialization = models.CharField("Specialization", max_length=200, blank=True)
    department = models.CharField("Department", max_length=100, blank=True)
    shift = models.CharField(
        "Shift",
        max_length=20,
        choices=[("DAY", "Day Shift"), ("NIGHT", "Night Shift"), ("ROTATING", "Rotating")],
        default="DAY",
    )
    ward_assigned = models.CharField("Assigned Ward", max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Nurse Profile"
        verbose_name_plural = "Nurse Profiles"

    def __str__(self):
        return f"Nurse {self.user.get_full_name()} - {self.department}"


class PatientProfile(models.Model):
    """Extended profile for patients linked to user accounts."""

    class BloodGroup(models.TextChoices):
        A_POS = "A+", "A+"
        A_NEG = "A-", "A-"
        B_POS = "B+", "B+"
        B_NEG = "B-", "B-"
        AB_POS = "AB+", "AB+"
        AB_NEG = "AB-", "AB-"
        O_POS = "O+", "O+"
        O_NEG = "O-", "O-"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="patient_profile")
    blood_group = models.CharField(
        "Blood Group", max_length=5, choices=BloodGroup.choices, blank=True
    )
    emergency_contact_name = models.CharField("Emergency Contact Name", max_length=200, blank=True)
    emergency_contact_phone = models.CharField(
        "Emergency Contact Phone", max_length=20, blank=True
    )
    emergency_contact_relationship = models.CharField(
        "Emergency Contact Relationship", max_length=50, blank=True
    )
    occupation = models.CharField("Occupation", max_length=100, blank=True)
    marital_status = models.CharField(
        "Marital Status",
        max_length=20,
        choices=[
            ("SINGLE", "Single"),
            ("MARRIED", "Married"),
            ("DIVORCED", "Divorced"),
            ("WIDOWED", "Widowed"),
        ],
        blank=True,
    )
    nationality = models.CharField("Nationality", max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Patient Profile"
        verbose_name_plural = "Patient Profiles"

    def __str__(self):
        return f"Patient: {self.user.get_full_name()}"
