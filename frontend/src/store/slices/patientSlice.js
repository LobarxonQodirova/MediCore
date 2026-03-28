/**
 * Redux slice for patient state.
 */

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import patientApi from "../../api/patientApi";

/* ------------------------------------------------------------------ */
/*  Async thunks                                                      */
/* ------------------------------------------------------------------ */

export const fetchPatients = createAsyncThunk(
  "patients/fetchAll",
  async (params = {}, { rejectWithValue }) => {
    try {
      return await patientApi.list(params);
    } catch (err) {
      return rejectWithValue(
        err.response?.data?.error?.message || "Failed to fetch patients."
      );
    }
  }
);

export const fetchPatientById = createAsyncThunk(
  "patients/fetchById",
  async (id, { rejectWithValue }) => {
    try {
      return await patientApi.get(id);
    } catch (err) {
      return rejectWithValue(
        err.response?.data?.error?.message || "Failed to fetch patient."
      );
    }
  }
);

export const createPatient = createAsyncThunk(
  "patients/create",
  async (data, { rejectWithValue }) => {
    try {
      return await patientApi.create(data);
    } catch (err) {
      return rejectWithValue(
        err.response?.data?.error?.details || "Failed to register patient."
      );
    }
  }
);

export const updatePatient = createAsyncThunk(
  "patients/update",
  async ({ id, data }, { rejectWithValue }) => {
    try {
      return await patientApi.update(id, data);
    } catch (err) {
      return rejectWithValue(
        err.response?.data?.error?.message || "Failed to update patient."
      );
    }
  }
);

export const searchPatients = createAsyncThunk(
  "patients/search",
  async (query, { rejectWithValue }) => {
    try {
      return await patientApi.search(query);
    } catch (err) {
      return rejectWithValue("Search failed.");
    }
  }
);

export const fetchPatientStats = createAsyncThunk(
  "patients/fetchStats",
  async (_, { rejectWithValue }) => {
    try {
      return await patientApi.statistics();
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
  selectedPatient: null,
  searchResults: [],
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
  error: null,
};

const patientSlice = createSlice({
  name: "patients",
  initialState,
  reducers: {
    clearSelectedPatient: (state) => {
      state.selectedPatient = null;
    },
    clearSearchResults: (state) => {
      state.searchResults = [];
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      /* fetchPatients */
      .addCase(fetchPatients.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(fetchPatients.fulfilled, (state, action) => {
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
      .addCase(fetchPatients.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload;
      })
      /* fetchPatientById */
      .addCase(fetchPatientById.pending, (state) => {
        state.isDetailLoading = true;
      })
      .addCase(fetchPatientById.fulfilled, (state, action) => {
        state.isDetailLoading = false;
        state.selectedPatient = action.payload;
      })
      .addCase(fetchPatientById.rejected, (state, action) => {
        state.isDetailLoading = false;
        state.error = action.payload;
      })
      /* createPatient */
      .addCase(createPatient.fulfilled, (state, action) => {
        const newPatient = action.payload.data || action.payload;
        state.list.unshift(newPatient);
      })
      /* updatePatient */
      .addCase(updatePatient.fulfilled, (state, action) => {
        const updated = action.payload.data || action.payload;
        const idx = state.list.findIndex((p) => p.id === updated.id);
        if (idx !== -1) state.list[idx] = updated;
        if (state.selectedPatient?.id === updated.id) {
          state.selectedPatient = updated;
        }
      })
      /* searchPatients */
      .addCase(searchPatients.fulfilled, (state, action) => {
        state.searchResults = action.payload.data || action.payload;
      })
      /* fetchPatientStats */
      .addCase(fetchPatientStats.fulfilled, (state, action) => {
        state.statistics = action.payload.data || action.payload;
      });
  },
});

export const { clearSelectedPatient, clearSearchResults, clearError } =
  patientSlice.actions;
export default patientSlice.reducer;
