/**
 * Redux slice for authentication state.
 */

import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import api from "../../api/axiosConfig";

/* ------------------------------------------------------------------ */
/*  Async thunks                                                      */
/* ------------------------------------------------------------------ */

export const login = createAsyncThunk(
  "auth/login",
  async ({ email, password }, { rejectWithValue }) => {
    try {
      const { data } = await api.post("/auth/login/", { email, password });
      localStorage.setItem("access_token", data.access);
      localStorage.setItem("refresh_token", data.refresh);
      return data;
    } catch (err) {
      return rejectWithValue(
        err.response?.data?.detail || "Login failed. Please check your credentials."
      );
    }
  }
);

export const fetchProfile = createAsyncThunk(
  "auth/fetchProfile",
  async (_, { rejectWithValue }) => {
    try {
      const { data } = await api.get("/auth/profile/");
      return data;
    } catch (err) {
      return rejectWithValue("Failed to fetch profile.");
    }
  }
);

export const updateProfile = createAsyncThunk(
  "auth/updateProfile",
  async (profileData, { rejectWithValue }) => {
    try {
      const { data } = await api.patch("/auth/profile/", profileData);
      return data;
    } catch (err) {
      return rejectWithValue(
        err.response?.data?.error?.message || "Failed to update profile."
      );
    }
  }
);

export const changePassword = createAsyncThunk(
  "auth/changePassword",
  async (passwordData, { rejectWithValue }) => {
    try {
      const { data } = await api.post("/auth/change-password/", passwordData);
      return data;
    } catch (err) {
      return rejectWithValue(
        err.response?.data?.error?.message || "Failed to change password."
      );
    }
  }
);

export const register = createAsyncThunk(
  "auth/register",
  async (userData, { rejectWithValue }) => {
    try {
      const { data } = await api.post("/auth/register/", userData);
      return data;
    } catch (err) {
      return rejectWithValue(
        err.response?.data?.error?.details || "Registration failed."
      );
    }
  }
);

/* ------------------------------------------------------------------ */
/*  Slice                                                             */
/* ------------------------------------------------------------------ */

const initialState = {
  user: null,
  isAuthenticated: !!localStorage.getItem("access_token"),
  isLoading: false,
  error: null,
  profileLoading: false,
};

const authSlice = createSlice({
  name: "auth",
  initialState,
  reducers: {
    logout: (state) => {
      state.user = null;
      state.isAuthenticated = false;
      state.error = null;
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      /* login */
      .addCase(login.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(login.fulfilled, (state) => {
        state.isLoading = false;
        state.isAuthenticated = true;
      })
      .addCase(login.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload;
      })
      /* fetchProfile */
      .addCase(fetchProfile.pending, (state) => {
        state.profileLoading = true;
      })
      .addCase(fetchProfile.fulfilled, (state, action) => {
        state.profileLoading = false;
        state.user = action.payload.data || action.payload;
      })
      .addCase(fetchProfile.rejected, (state) => {
        state.profileLoading = false;
      })
      /* updateProfile */
      .addCase(updateProfile.fulfilled, (state, action) => {
        state.user = action.payload.data || action.payload;
      })
      /* register */
      .addCase(register.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(register.fulfilled, (state) => {
        state.isLoading = false;
      })
      .addCase(register.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload;
      });
  },
});

export const { logout, clearError } = authSlice.actions;
export default authSlice.reducer;
