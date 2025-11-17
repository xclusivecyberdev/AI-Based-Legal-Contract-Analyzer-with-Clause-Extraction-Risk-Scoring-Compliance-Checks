import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import api from '../services/api';

interface Contract {
  id: number;
  title: string;
  filename: string;
  risk_score?: number;
  risk_level?: string;
  compliance_score?: number;
  status: string;
  created_at: string;
}

interface ContractsState {
  contracts: Contract[];
  currentContract: any | null;
  loading: boolean;
  error: string | null;
}

const initialState: ContractsState = {
  contracts: [],
  currentContract: null,
  loading: false,
  error: null,
};

export const fetchContracts = createAsyncThunk(
  'contracts/fetchContracts',
  async () => {
    const response = await api.get('/contracts');
    return response.data;
  }
);

export const fetchContract = createAsyncThunk(
  'contracts/fetchContract',
  async (id: number) => {
    const response = await api.get(`/contracts/${id}`);
    return response.data;
  }
);

export const uploadContract = createAsyncThunk(
  'contracts/uploadContract',
  async (formData: FormData) => {
    const response = await api.post('/contracts/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  }
);

export const analyzeContract = createAsyncThunk(
  'contracts/analyzeContract',
  async (id: number) => {
    const response = await api.post(`/contracts/${id}/analyze`);
    return response.data;
  }
);

const contractsSlice = createSlice({
  name: 'contracts',
  initialState,
  reducers: {
    clearCurrentContract: (state) => {
      state.currentContract = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch contracts
      .addCase(fetchContracts.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchContracts.fulfilled, (state, action) => {
        state.loading = false;
        state.contracts = action.payload;
      })
      .addCase(fetchContracts.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to fetch contracts';
      })
      // Fetch contract
      .addCase(fetchContract.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchContract.fulfilled, (state, action) => {
        state.loading = false;
        state.currentContract = action.payload;
      })
      .addCase(fetchContract.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to fetch contract';
      })
      // Upload contract
      .addCase(uploadContract.fulfilled, (state, action) => {
        state.contracts.push(action.payload);
      })
      // Analyze contract
      .addCase(analyzeContract.fulfilled, (state, action) => {
        // Update contract in list if needed
      });
  },
});

export const { clearCurrentContract } = contractsSlice.actions;
export default contractsSlice.reducer;
