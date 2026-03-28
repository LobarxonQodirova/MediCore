/**
 * API functions for doctor-related endpoints.
 */

import api from "./axiosConfig";

const DOCTORS_URL = "/doctors";

export const doctorApi = {
  /** List doctors with optional filters. */
  list: (params = {}) =>
    api.get(`${DOCTORS_URL}/`, { params }).then((r) => r.data),

  /** Get a single doctor by ID. */
  get: (id) => api.get(`${DOCTORS_URL}/${id}/`).then((r) => r.data),

  /** Create a new doctor record. */
  create: (data) => api.post(`${DOCTORS_URL}/`, data).then((r) => r.data),

  /** Update a doctor record. */
  update: (id, data) =>
    api.patch(`${DOCTORS_URL}/${id}/`, data).then((r) => r.data),

  /** Get a doctor's weekly schedule. */
  getSchedule: (doctorId) =>
    api.get(`${DOCTORS_URL}/${doctorId}/schedule/`).then((r) => r.data),

  /** Get available slots for a doctor on a specific date. */
  getAvailableSlots: (doctorId, date) =>
    api
      .get(`${DOCTORS_URL}/${doctorId}/available_slots/`, {
        params: { date },
      })
      .then((r) => r.data),

  /** Get doctors grouped by specialization. */
  bySpecialization: () =>
    api.get(`${DOCTORS_URL}/by_specialization/`).then((r) => r.data),

  /** Get doctor statistics. */
  statistics: () =>
    api.get(`${DOCTORS_URL}/statistics/`).then((r) => r.data),

  /* ---- Specializations ---- */

  /** List specializations. */
  listSpecializations: () =>
    api.get(`${DOCTORS_URL}/specializations/`).then((r) => r.data),

  /** Create a specialization. */
  createSpecialization: (data) =>
    api.post(`${DOCTORS_URL}/specializations/`, data).then((r) => r.data),

  /* ---- Schedules ---- */

  /** List all schedules. */
  listSchedules: (params = {}) =>
    api
      .get(`${DOCTORS_URL}/schedules/`, { params })
      .then((r) => r.data),

  /** Create or update a schedule entry. */
  saveSchedule: (data) =>
    data.id
      ? api
          .patch(`${DOCTORS_URL}/schedules/${data.id}/`, data)
          .then((r) => r.data)
      : api.post(`${DOCTORS_URL}/schedules/`, data).then((r) => r.data),
};

export default doctorApi;
