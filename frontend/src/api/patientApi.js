/**
 * API functions for patient-related endpoints.
 */

import api from "./axiosConfig";

const PATIENTS_URL = "/patients";

export const patientApi = {
  /** List patients with optional filters/search/pagination. */
  list: (params = {}) =>
    api.get(`${PATIENTS_URL}/`, { params }).then((r) => r.data),

  /** Get a single patient by ID. */
  get: (id) => api.get(`${PATIENTS_URL}/${id}/`).then((r) => r.data),

  /** Register a new patient. */
  create: (data) => api.post(`${PATIENTS_URL}/`, data).then((r) => r.data),

  /** Update an existing patient. */
  update: (id, data) =>
    api.patch(`${PATIENTS_URL}/${id}/`, data).then((r) => r.data),

  /** Soft-delete (deactivate) a patient. */
  delete: (id) => api.delete(`${PATIENTS_URL}/${id}/`).then((r) => r.data),

  /** Search patients by query string. */
  search: (query) =>
    api
      .get(`${PATIENTS_URL}/search/`, { params: { q: query } })
      .then((r) => r.data),

  /** Get patient statistics. */
  statistics: () =>
    api.get(`${PATIENTS_URL}/statistics/`).then((r) => r.data),

  /** Get medical history for a patient. */
  getMedicalHistory: (patientId) =>
    api
      .get(`${PATIENTS_URL}/${patientId}/medical_history/`)
      .then((r) => r.data),

  /** Get allergies for a patient. */
  getAllergies: (patientId) =>
    api.get(`${PATIENTS_URL}/${patientId}/allergies/`).then((r) => r.data),

  /** Get insurance records for a patient. */
  getInsurance: (patientId) =>
    api.get(`${PATIENTS_URL}/${patientId}/insurance/`).then((r) => r.data),

  /** Add a medical history entry. */
  addMedicalHistory: (data) =>
    api.post(`${PATIENTS_URL}/medical-history/`, data).then((r) => r.data),

  /** Add an allergy record. */
  addAllergy: (data) =>
    api.post(`${PATIENTS_URL}/allergies/`, data).then((r) => r.data),

  /** Add an insurance record. */
  addInsurance: (data) =>
    api.post(`${PATIENTS_URL}/insurance/`, data).then((r) => r.data),
};

export default patientApi;
