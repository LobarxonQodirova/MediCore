/**
 * API functions for appointment-related endpoints.
 */

import api from "./axiosConfig";

const APPOINTMENTS_URL = "/appointments";

export const appointmentApi = {
  /** List appointments with optional filters/search. */
  list: (params = {}) =>
    api.get(`${APPOINTMENTS_URL}/`, { params }).then((r) => r.data),

  /** Get a single appointment by ID. */
  get: (id) => api.get(`${APPOINTMENTS_URL}/${id}/`).then((r) => r.data),

  /** Book a new appointment. */
  create: (data) =>
    api.post(`${APPOINTMENTS_URL}/`, data).then((r) => r.data),

  /** Update appointment details. */
  update: (id, data) =>
    api.patch(`${APPOINTMENTS_URL}/${id}/`, data).then((r) => r.data),

  /* ---- Status transitions ---- */

  /** Confirm a scheduled appointment. */
  confirm: (id) =>
    api.post(`${APPOINTMENTS_URL}/${id}/confirm/`).then((r) => r.data),

  /** Check in a patient. */
  checkIn: (id) =>
    api.post(`${APPOINTMENTS_URL}/${id}/check_in/`).then((r) => r.data),

  /** Start the consultation. */
  start: (id) =>
    api.post(`${APPOINTMENTS_URL}/${id}/start/`).then((r) => r.data),

  /** Complete the consultation with notes. */
  complete: (id, data = {}) =>
    api
      .post(`${APPOINTMENTS_URL}/${id}/complete/`, data)
      .then((r) => r.data),

  /** Cancel an appointment with a reason. */
  cancel: (id, reason) =>
    api
      .post(`${APPOINTMENTS_URL}/${id}/cancel/`, { reason })
      .then((r) => r.data),

  /** Mark as no-show. */
  noShow: (id) =>
    api.post(`${APPOINTMENTS_URL}/${id}/no_show/`).then((r) => r.data),

  /* ---- Queries ---- */

  /** Get today's appointments, optionally filtered by doctor. */
  today: (doctorId = null) =>
    api
      .get(`${APPOINTMENTS_URL}/today/`, {
        params: doctorId ? { doctor: doctorId } : {},
      })
      .then((r) => r.data),

  /** Get upcoming appointments (next 7 days). */
  upcoming: () =>
    api.get(`${APPOINTMENTS_URL}/upcoming/`).then((r) => r.data),

  /** Get appointment statistics. */
  statistics: () =>
    api.get(`${APPOINTMENTS_URL}/statistics/`).then((r) => r.data),

  /* ---- Slots ---- */

  /** List appointment slots. */
  listSlots: (params = {}) =>
    api
      .get(`${APPOINTMENTS_URL}/slots/`, { params })
      .then((r) => r.data),

  /** Create an appointment slot. */
  createSlot: (data) =>
    api.post(`${APPOINTMENTS_URL}/slots/`, data).then((r) => r.data),
};

export default appointmentApi;
