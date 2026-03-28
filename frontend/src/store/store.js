/**
 * Redux store configuration for MediCore.
 */

import { configureStore } from "@reduxjs/toolkit";

import appointmentReducer from "./slices/appointmentSlice";
import authReducer from "./slices/authSlice";
import patientReducer from "./slices/patientSlice";

const store = configureStore({
  reducer: {
    auth: authReducer,
    patients: patientReducer,
    appointments: appointmentReducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        // Allow dates in actions
        ignoredActions: [
          "appointments/fetchToday/fulfilled",
          "appointments/fetchUpcoming/fulfilled",
        ],
      },
    }),
  devTools: process.env.NODE_ENV !== "production",
});

export default store;
