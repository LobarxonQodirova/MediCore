/**
 * Paginated, searchable patient list table.
 */

import React, { useCallback, useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { Link, useSearchParams } from "react-router-dom";
import { fetchPatients } from "../../store/slices/patientSlice";
import { formatDate } from "../../utils/formatters";

const PatientList = () => {
  const dispatch = useDispatch();
  const { list, pagination, isLoading, error } = useSelector(
    (state) => state.patients
  );
  const [searchParams, setSearchParams] = useSearchParams();
  const [filters, setFilters] = useState({
    search: searchParams.get("search") || "",
    status: searchParams.get("status") || "",
    gender: searchParams.get("gender") || "",
    page: parseInt(searchParams.get("page") || "1", 10),
  });

  const loadPatients = useCallback(() => {
    const params = {};
    if (filters.search) params.search = filters.search;
    if (filters.status) params.status = filters.status;
    if (filters.gender) params.gender = filters.gender;
    if (filters.page > 1) params.page = filters.page;
    dispatch(fetchPatients(params));
  }, [dispatch, filters]);

  useEffect(() => {
    loadPatients();
  }, [loadPatients]);

  const handleFilterChange = (key, value) => {
    const next = { ...filters, [key]: value, page: 1 };
    setFilters(next);
    const params = {};
    Object.entries(next).forEach(([k, v]) => {
      if (v && v !== "1") params[k] = v;
    });
    setSearchParams(params);
  };

  const handlePageChange = (newPage) => {
    setFilters((prev) => ({ ...prev, page: newPage }));
    setSearchParams((prev) => {
      prev.set("page", newPage.toString());
      return prev;
    });
  };

  if (error) {
    return <div className="alert alert-error">{error}</div>;
  }

  return (
    <div className="patient-list">
      {/* Toolbar */}
      <div className="list-toolbar">
        <div className="toolbar-filters">
          <input
            type="text"
            placeholder="Search patients..."
            value={filters.search}
            onChange={(e) => handleFilterChange("search", e.target.value)}
            className="filter-input"
          />
          <select
            value={filters.status}
            onChange={(e) => handleFilterChange("status", e.target.value)}
            className="filter-select"
          >
            <option value="">All Statuses</option>
            <option value="ACTIVE">Active</option>
            <option value="INACTIVE">Inactive</option>
          </select>
          <select
            value={filters.gender}
            onChange={(e) => handleFilterChange("gender", e.target.value)}
            className="filter-select"
          >
            <option value="">All Genders</option>
            <option value="M">Male</option>
            <option value="F">Female</option>
            <option value="O">Other</option>
          </select>
        </div>

        <Link to="/patients/new" className="btn btn-primary">
          + Register Patient
        </Link>
      </div>

      {/* Table */}
      {isLoading ? (
        <div className="loading-spinner">Loading patients...</div>
      ) : (
        <>
          <table className="data-table">
            <thead>
              <tr>
                <th>MRN</th>
                <th>Name</th>
                <th>Date of Birth</th>
                <th>Age</th>
                <th>Gender</th>
                <th>Phone</th>
                <th>Status</th>
                <th>Registered</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {list.length === 0 ? (
                <tr>
                  <td colSpan="9" className="empty-state">
                    No patients found.
                  </td>
                </tr>
              ) : (
                list.map((patient) => (
                  <tr key={patient.id}>
                    <td className="font-mono">{patient.mrn}</td>
                    <td>
                      <Link
                        to={`/patients/${patient.id}`}
                        className="text-link"
                      >
                        {patient.full_name ||
                          `${patient.first_name} ${patient.last_name}`}
                      </Link>
                    </td>
                    <td>{formatDate(patient.date_of_birth)}</td>
                    <td>{patient.age}</td>
                    <td>
                      <span className={`badge badge-gender-${patient.gender}`}>
                        {patient.gender === "M"
                          ? "Male"
                          : patient.gender === "F"
                          ? "Female"
                          : "Other"}
                      </span>
                    </td>
                    <td>{patient.phone}</td>
                    <td>
                      <span
                        className={`badge badge-status-${patient.status?.toLowerCase()}`}
                      >
                        {patient.status}
                      </span>
                    </td>
                    <td>{formatDate(patient.registered_at)}</td>
                    <td>
                      <Link
                        to={`/patients/${patient.id}`}
                        className="btn btn-sm"
                      >
                        View
                      </Link>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>

          {/* Pagination */}
          {pagination.totalPages > 1 && (
            <div className="pagination">
              <button
                disabled={!pagination.previous}
                onClick={() => handlePageChange(pagination.currentPage - 1)}
                className="btn btn-sm"
              >
                Previous
              </button>
              <span className="pagination-info">
                Page {pagination.currentPage} of {pagination.totalPages} (
                {pagination.count} total)
              </span>
              <button
                disabled={!pagination.next}
                onClick={() => handlePageChange(pagination.currentPage + 1)}
                className="btn btn-sm"
              >
                Next
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default PatientList;
