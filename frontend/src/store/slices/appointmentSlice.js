/**
 * Redux slice for appointment state.
 */

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import appointmentApi from "../../api/appointmentApi";

/* ------------------------------------------------------------------ */
/*  Async thunks                                                      */
/* ------------------------------------------------------------------ */

export const fetchAppointments = createAsyncThunk(
  "appointments/fetchAll",
  async (params = {}, { rejectWithValue }) => {
    try {
      return await appointmentApi.list(params);
    } catch (err) {
      return rejectWithValue(
        err.response?.data?.error?.message || "Failed to fetch appointments."
      );
    }
  }
);

export const fetchAppointmentById = createAsyncThunk(
  "appointments/fetchById",
  async (id, { rejectWithValue }) => {
    try {
      return await appointmentApi.get(id);
    } catch (err) {
      return rejectWithValue("Failed to fetch appointment.");
    }
  }
);

export const createAppointment = createAsyncThunk(
  "appointments/create",
  async (data, { rejectWithValue }) => {
    try {
      return await appointmentApi.create(data);
    } catch (err) {
      return rejectWithValue(
        err.response?.data?.error?.details || "Failed to book appointment."
      );
    }
  }
);

export const fetchTodayAppointments = createAsyncThunk(
  "appointments/fetchToday",
  async (doctorId = null, { rejectWithValue }) => {
    try {
      return await appointmentApi.today(doctorId);
    } catch (err) {
      return rejectWithValue("Failed to fetch today's appointments.");
    }
  }
);

export const fetchUpcomingAppointments = createAsyncThunk(
  "appointments/fetchUpcoming",
  async (_, { rejectWithValue }) => {
    try {
      return await appointmentApi.upcoming();
    } catch (err) {
      return rejectWithValue("Failed to fetch upcoming appointments.");
    }
  }
);

export const confirmAppointment = createAsyncThunk(
  "appointments/confirm",
  async (id, { rejectWithValue }) => {
    try {
      return await appointmentApi.confirm(id);
    } catch (err) {
      return rejectWithValue(
        err.response?.data?.message || "Failed to confirm."
      );
    }
  }
);

export const checkInAppointment = createAsyncThunk(
  "appointments/checkIn",
  async (id, { rejectWithValue }) => {
    try {
      return await appointmentApi.checkIn(id);
    } catch (err) {
      return rejectWithValue(
        err.response?.data?.message || "Failed to check in."
      );
    }
  }
);

export const cancelAppointment = createAsyncThunk(
  "appointments/cancel",
  async ({ id, reason }, { rejectWithValue }) => {
    try {
      return await appointmentApi.cancel(id, reason);
    } catch (err) {
      return rejectWithValue(
        err.response?.data?.message || "Failed to cancel."
      );
    }
  }
);

export const fetchAppointmentStats = createAsyncThunk(
  "appointments/fetchStats",
  async (_, { rejectWithValue }) => {
    try {
      return await appointmentApi.statistics();
    } catch (err) {
      return rejectWithValue("Failed to fetch statistics.");
    }
  }
);

/* ------------------------------------------------------------------ */
/*  Slice                                                             */
/* ------------------------------------------------------------------ */

const initialState = {
  list: [],
  todayList: [],
  upcomingList: [],
  selectedAppointment: null,
  statistics: null,
  pagination: {
    count: 0,
    totalPages: 0,
    currentPage: 1,
    pageSize: 20,
    next: null,
    previous: null,
  },
  isLoading: false,
  isDetailLoading: false,
  isSubmitting: false,
  error: null,
};

const appointmentSlice = createSlice({
  name: "appointments",
  initialState,
  reducers: {
    clearSelectedAppointment: (state) => {
      state.selectedAppointment = null;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      /* fetchAppointments */
      .addCase(fetchAppointments.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(fetchAppointments.fulfilled, (state, action) => {
        state.isLoading = false;
        const payload = action.payload;
        state.list = payload.results || payload.data || payload;
        if (payload.count !== undefined) {
          state.pagination = {
            count: payload.count,
            totalPages: payload.total_pages,
            currentPage: payload.current_page,
            pageSize: payload.page_size,
            next: payload.next,
            previous: payload.previous,
          };
        }
      })
      .addCase(fetchAppointments.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload;
      })
      /* fetchById */
      .addCase(fetchAppointmentById.pending, (state) => {
        state.isDetailLoading = true;
      })
      .addCase(fetchAppointmentById.fulfilled, (state, action) => {
        state.isDetailLoading = false;
        state.selectedAppointment = action.payload;
      })
      .addCase(fetchAppointmentById.rejected, (state, action) => {
        state.isDetailLoading = false;
        state.error = action.payload;
      })
      /* createAppointment */
      .addCase(createAppointment.pending, (state) => {
        state.isSubmitting = true;
        state.error = null;
      })
      .addCase(createAppointment.fulfilled, (state, action) => {
        state.isSubmitting = false;
        const newAppt = action.payload.data || action.payload;
        state.list.unshift(newAppt);
      })
      .addCase(createAppointment.rejected, (state, action) => {
        state.isSubmitting = false;
        state.error = action.payload;
      })
      /* fetchToday */
      .addCase(fetchTodayAppointments.fulfilled, (state, action) => {
        state.todayList = action.payload.data || action.payload;
      })
      /* fetchUpcoming */
      .addCase(fetchUpcomingAppointments.fulfilled, (state, action) => {
        state.upcomingList = action.payload.data || action.payload;
      })
      /* confirmAppointment */
      .addCase(confirmAppointment.fulfilled, (state, action) => {
        const updated = action.payload.data || action.payload;
        const idx = state.list.findIndex((a) => a.id === updated.id);
        if (idx !== -1) state.list[idx] = updated;
        if (state.selectedAppointment?.id === updated.id) {
          state.selectedAppointment = updated;
        }
      })
      /* checkInAppointment */
      .addCase(checkInAppointment.fulfilled, (state, action) => {
        const updated = action.payload.data || action.payload;
        const idx = state.list.findIndex((a) => a.id === updated.id);
        if (idx !== -1) state.list[idx] = updated;
      })
      /* cancelAppointment */
      .addCase(cancelAppointment.fulfilled, (state, action) => {
        const updated = action.payload.data || action.payload;
        const idx = state.list.findIndex((a) => a.id === updated.id);
        if (idx !== -1) state.list[idx] = updated;
      })
      /* stats */
      .addCase(fetchAppointmentStats.fulfilled, (state, action) => {
        state.statistics = action.payload.data || action.payload;
      });
  },
});

export const { clearSelectedAppointment, clearError } =
  appointmentSlice.actions;
export default appointmentSlice.reducer;
