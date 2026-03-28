/**
 * Patient profile detail view with tabs for demographics, history, etc.
 */

import React, { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { useParams } from "react-router-dom";
import {
  clearSelectedPatient,
  fetchPatientById,
} from "../../store/slices/patientSlice";
import { formatDate, formatDateTime } from "../../utils/formatters";
import MedicalHistory from "./MedicalHistory";

const TABS = [
  { key: "overview", label: "Overview" },
  { key: "history", label: "Medical History" },
  { key: "allergies", label: "Allergies" },
  { key: "insurance", label: "Insurance" },
  { key: "appointments", label: "Appointments" },
];

const PatientProfile = () => {
  const { id } = useParams();
  const dispatch = useDispatch();
  const { selectedPatient: patient, isDetailLoading } = useSelector(
    (state) => state.patients
  );
  const [activeTab, setActiveTab] = useState("overview");

  useEffect(() => {
    dispatch(fetchPatientById(id));
    return () => dispatch(clearSelectedPatient());
  }, [dispatch, id]);

  if (isDetailLoading || !patient) {
    return <div className="loading-spinner">Loading patient profile...</div>;
  }

  return (
    <div className="patient-profile">
      {/* Header */}
      <div className="profile-header">
        <div className="profile-avatar">
          {patient.first_name?.[0]}
          {patient.last_name?.[0]}
        </div>
        <div className="profile-info">
          <h2 className="profile-name">
            {patient.first_name} {patient.last_name}
          </h2>
          <p className="profile-mrn">MRN: {patient.mrn}</p>
          <div className="profile-meta">
            <span>
              Age: {patient.age} | Gender:{" "}
              {patient.gender === "M"
                ? "Male"
                : patient.gender === "F"
                ? "Female"
                : "Other"}
            </span>
            {patient.blood_group && (
              <span> | Blood Group: {patient.blood_group}</span>
            )}
            <span>
              {" "}
              | Status:{" "}
              <span
                className={`badge badge-status-${patient.status?.toLowerCase()}`}
              >
                {patient.status}
              </span>
            </span>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="profile-tabs">
        {TABS.map((tab) => (
          <button
            key={tab.key}
            className={`tab-btn ${activeTab === tab.key ? "tab-btn--active" : ""}`}
            onClick={() => setActiveTab(tab.key)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab content */}
      <div className="profile-tab-content">
        {activeTab === "overview" && (
          <div className="tab-overview">
            <div className="info-grid">
              <div className="info-section">
                <h3>Personal Information</h3>
                <dl className="info-list">
                  <dt>Date of Birth</dt>
                  <dd>{formatDate(patient.date_of_birth)}</dd>
                  <dt>Phone</dt>
                  <dd>{patient.phone}</dd>
                  <dt>Email</dt>
                  <dd>{patient.email || "N/A"}</dd>
                  <dt>Occupation</dt>
                  <dd>{patient.occupation || "N/A"}</dd>
                  <dt>Marital Status</dt>
                  <dd>{patient.marital_status || "N/A"}</dd>
                  <dt>Nationality</dt>
                  <dd>{patient.nationality || "N/A"}</dd>
                </dl>
              </div>
              <div className="info-section">
                <h3>Address</h3>
                <dl className="info-list">
                  <dt>Address</dt>
                  <dd>{patient.address}</dd>
                  <dt>City</dt>
                  <dd>{patient.city || "N/A"}</dd>
                  <dt>State</dt>
                  <dd>{patient.state || "N/A"}</dd>
                  <dt>ZIP Code</dt>
                  <dd>{patient.zip_code || "N/A"}</dd>
                  <dt>Country</dt>
                  <dd>{patient.country}</dd>
                </dl>
              </div>
              <div className="info-section">
                <h3>Emergency Contact</h3>
                <dl className="info-list">
                  <dt>Name</dt>
                  <dd>{patient.emergency_contact_name}</dd>
                  <dt>Phone</dt>
                  <dd>{patient.emergency_contact_phone}</dd>
                  <dt>Relationship</dt>
                  <dd>{patient.emergency_contact_relationship}</dd>
                </dl>
              </div>
              <div className="info-section">
                <h3>Registration</h3>
                <dl className="info-list">
                  <dt>Registered At</dt>
                  <dd>{formatDateTime(patient.registered_at)}</dd>
                  <dt>Last Updated</dt>
                  <dd>{formatDateTime(patient.updated_at)}</dd>
                </dl>
                {patient.notes && (
                  <>
                    <h4>Notes</h4>
                    <p className="patient-notes">{patient.notes}</p>
                  </>
                )}
              </div>
            </div>
          </div>
        )}

        {activeTab === "history" && (
          <MedicalHistory patientId={id} histories={patient.medical_histories} />
        )}

        {activeTab === "allergies" && (
          <div className="tab-allergies">
            <h3>Allergies</h3>
            {patient.allergies?.length === 0 ? (
              <p className="empty-state">No known allergies recorded.</p>
            ) : (
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Allergen</th>
                    <th>Type</th>
                    <th>Reaction</th>
                    <th>Severity</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {patient.allergies?.map((allergy) => (
                    <tr key={allergy.id}>
                      <td>{allergy.allergen}</td>
                      <td>{allergy.type_display}</td>
                      <td>{allergy.reaction}</td>
                      <td>
                        <span
                          className={`badge badge-severity-${allergy.severity?.toLowerCase()}`}
                        >
                          {allergy.severity_display}
                        </span>
                      </td>
                      <td>{allergy.is_active ? "Active" : "Resolved"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        )}

        {activeTab === "insurance" && (
          <div className="tab-insurance">
            <h3>Insurance Records</h3>
            {patient.insurance_records?.length === 0 ? (
              <p className="empty-state">No insurance records found.</p>
            ) : (
              <div className="card-grid">
                {patient.insurance_records?.map((ins) => (
                  <div key={ins.id} className="card insurance-card">
                    <div className="card-header">
                      <h4>{ins.provider_name}</h4>
                      <span
                        className={`badge badge-status-${ins.status?.toLowerCase()}`}
                      >
                        {ins.status_display}
                      </span>
                    </div>
                    <div className="card-body">
                      <p>Policy: {ins.policy_number}</p>
                      <p>Coverage: {ins.coverage_type} ({ins.coverage_percentage}%)</p>
                      <p>
                        Valid: {formatDate(ins.effective_date)} -{" "}
                        {formatDate(ins.expiry_date)}
                      </p>
                      {ins.is_primary && (
                        <span className="badge badge-primary">Primary</span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === "appointments" && (
          <div className="tab-appointments">
            <p>
              <a href={`/appointments?patient=${id}`} className="text-link">
                View all appointments for this patient
              </a>
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default PatientProfile;
