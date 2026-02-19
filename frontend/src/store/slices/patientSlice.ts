import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import patientService from '../../services/patientService';

interface Patient {
  id: number;
  userId: number;
  dateOfBirth: string;
  bloodType: string;
  allergies: string[];
  medicalHistory: string;
}

interface PatientState {
  profile: Patient | null;
  records: any[];
  isLoading: boolean;
  error: string | null;
}

const initialState: PatientState = {
  profile: null,
  records: [],
  isLoading: false,
  error: null,
};

export const fetchPatientProfile = createAsyncThunk(
  'patient/fetchProfile',
  async (_, { rejectWithValue }) => {
    try {
      const response = await patientService.getProfile();
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch profile');
    }
  }
);

export const fetchMedicalRecords = createAsyncThunk(
  'patient/fetchRecords',
  async (_, { rejectWithValue }) => {
    try {
      const response = await patientService.getMedicalRecords();
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch records');
    }
  }
);

const patientSlice = createSlice({
  name: 'patient',
  initialState,
  reducers: {
    clearPatientError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchPatientProfile.pending, (state) => {
        state.isLoading = true;
      })
      .addCase(fetchPatientProfile.fulfilled, (state, action: PayloadAction<Patient>) => {
        state.isLoading = false;
        state.profile = action.payload;
      })
      .addCase(fetchPatientProfile.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      })
      .addCase(fetchMedicalRecords.pending, (state) => {
        state.isLoading = true;
      })
      .addCase(fetchMedicalRecords.fulfilled, (state, action: PayloadAction<any[]>) => {
        state.isLoading = false;
        state.records = action.payload;
      })
      .addCase(fetchMedicalRecords.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      });
  },
});

export const { clearPatientError } = patientSlice.actions;
export default patientSlice.reducer;
