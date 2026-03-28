/**
 * Medical history timeline for a patient.
 */

import React, { useEffect, useState } from "react";
import patientApi from "../../api/patientApi";
import { formatDate } from "../../utils/formatters";

const CONDITION_TYPES = {
  CHRONIC: { label: "Chronic", color: "#e74c3c" },
  SURGICAL: { label: "Surgical", color: "#3498db" },
  FAMILY: { label: "Family History", color: "#9b59b6" },
  SOCIAL: { label: "Social", color: "#f39c12" },
  PAST: { label: "Past Medical", color: "#2ecc71" },
};

const MedicalHistory = ({ patientId, histories: propHistories }) => {
  const [histories, setHistories] = useState(propHistories || []);
  const [loading, setLoading] = useState(!propHistories);
  const [filterType, setFilterType] = useState("");

  useEffect(() => {
    if (!propHistories) {
      setLoading(true);
      patientApi
        .getMedicalHistory(patientId)
        .then((res) => setHistories(res.data || res))
        .catch(() => setHistories([]))
        .finally(() => setLoading(false));
    }
  }, [patientId, propHistories]);

  const filteredHistories = filterType
    ? histories.filter((h) => h.condition_type === filterType)
    : histories;

  if (loading) return <div className="loading-spinner">Loading history...</div>;

  return (
    <div className="medical-history">
      <div className="history-toolbar">
        <h3>Medical History</h3>
        <div className="filter-group">
          <select
            value={filterType}
            onChange={(e) => setFilterType(e.target.value)}
            className="filter-select"
          >
            <option value="">All Types</option>
            {Object.entries(CONDITION_TYPES).map(([key, { label }]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
          <span className="result-count">
            {filteredHistories.length} record
            {filteredHistories.length !== 1 ? "s" : ""}
          </span>
        </div>
      </div>

      {filteredHistories.length === 0 ? (
        <p className="empty-state">No medical history records found.</p>
      ) : (
        <div className="history-timeline">
          {filteredHistories.map((entry) => {
            const typeInfo = CONDITION_TYPES[entry.condition_type] || {
              label: entry.condition_type,
              color: "#95a5a6",
            };
            return (
              <div key={entry.id} className="timeline-item">
                <div
                  className="timeline-marker"
                  style={{ backgroundColor: typeInfo.color }}
                />
                <div className="timeline-content">
                  <div className="timeline-header">
                    <h4 className="timeline-title">{entry.condition_name}</h4>
                    <span
                      className="badge"
                      style={{
                        backgroundColor: typeInfo.color,
                        color: "#fff",
                      }}
                    >
                      {entry.condition_type_display || typeInfo.label}
                    </span>
                  </div>
                  {entry.description && (
                    <p className="timeline-description">{entry.description}</p>
                  )}
                  <div className="timeline-meta">
                    {entry.diagnosed_date && (
                      <span>Diagnosed: {formatDate(entry.diagnosed_date)}</span>
                    )}
                    <span>
                      Status:{" "}
                      {entry.is_resolved ? (
                        <span className="text-success">
                          Resolved
                          {entry.resolved_date
                            ? ` (${formatDate(entry.resolved_date)})`
                            : ""}
                        </span>
                      ) : (
                        <span className="text-warning">Ongoing</span>
                      )}
                    </span>
                  </div>
                  {entry.notes && (
                    <p className="timeline-notes">Notes: {entry.notes}</p>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default MedicalHistory;
