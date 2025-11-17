import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDispatch } from 'react-redux';
import {
  Container,
  Typography,
  Paper,
  Box,
  Button,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Alert,
  CircularProgress,
  LinearProgress,
} from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import { AppDispatch } from '../store';
import { uploadContract, analyzeContract } from '../store/contractsSlice';
import api from '../services/api';

const UploadContract: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch<AppDispatch>();

  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState('');
  const [documentType, setDocumentType] = useState('');
  const [jurisdiction, setJurisdiction] = useState('');
  const [industry, setIndustry] = useState('');
  const [uploading, setUploading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    if (event.target.files && event.target.files[0]) {
      const selectedFile = event.target.files[0];
      if (selectedFile.type !== 'application/pdf') {
        setError('Only PDF files are supported');
        return;
      }
      setFile(selectedFile);
      if (!title) {
        setTitle(selectedFile.name.replace('.pdf', ''));
      }
      setError(null);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file');
      return;
    }

    setUploading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      if (title) formData.append('title', title);
      if (documentType) formData.append('document_type', documentType);
      if (jurisdiction) formData.append('jurisdiction', jurisdiction);
      if (industry) formData.append('industry', industry);

      const response = await api.post('/contracts/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      const contractId = response.data.id;
      setSuccess('Contract uploaded successfully!');

      // Start analysis
      setAnalyzing(true);
      await api.post(`/contracts/${contractId}/analyze`);

      setSuccess('Contract analyzed successfully!');

      // Navigate to contract detail
      setTimeout(() => {
        navigate(`/contracts/${contractId}`);
      }, 1500);

    } catch (err: any) {
      setError(err.response?.data?.detail || 'Error uploading contract');
    } finally {
      setUploading(false);
      setAnalyzing(false);
    }
  };

  return (
    <Container maxWidth="md">
      <Paper sx={{ p: 4 }}>
        <Typography variant="h4" gutterBottom>
          Upload Contract
        </Typography>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {success && (
          <Alert severity="success" sx={{ mb: 2 }}>
            {success}
          </Alert>
        )}

        <Box sx={{ mt: 3 }}>
          {/* File Upload */}
          <Box sx={{ mb: 3 }}>
            <Button
              variant="outlined"
              component="label"
              startIcon={<CloudUploadIcon />}
              fullWidth
              sx={{ height: 100, fontSize: '1.1rem' }}
            >
              {file ? file.name : 'Select PDF File'}
              <input
                type="file"
                hidden
                accept=".pdf"
                onChange={handleFileChange}
              />
            </Button>
          </Box>

          {/* Contract Details */}
          <TextField
            fullWidth
            label="Contract Title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            sx={{ mb: 2 }}
          />

          <FormControl fullWidth sx={{ mb: 2 }}>
            <InputLabel>Document Type</InputLabel>
            <Select
              value={documentType}
              label="Document Type"
              onChange={(e) => setDocumentType(e.target.value)}
            >
              <MenuItem value="">None</MenuItem>
              <MenuItem value="NDA">NDA</MenuItem>
              <MenuItem value="Employment">Employment Agreement</MenuItem>
              <MenuItem value="SaaS">SaaS Agreement</MenuItem>
              <MenuItem value="Service">Service Agreement</MenuItem>
              <MenuItem value="MSA">Master Service Agreement</MenuItem>
              <MenuItem value="Lease">Lease Agreement</MenuItem>
              <MenuItem value="Purchase">Purchase Agreement</MenuItem>
              <MenuItem value="Other">Other</MenuItem>
            </Select>
          </FormControl>

          <FormControl fullWidth sx={{ mb: 2 }}>
            <InputLabel>Jurisdiction</InputLabel>
            <Select
              value={jurisdiction}
              label="Jurisdiction"
              onChange={(e) => setJurisdiction(e.target.value)}
            >
              <MenuItem value="">None</MenuItem>
              <MenuItem value="US">United States</MenuItem>
              <MenuItem value="EU">European Union</MenuItem>
              <MenuItem value="UK">United Kingdom</MenuItem>
              <MenuItem value="California">California</MenuItem>
              <MenuItem value="New York">New York</MenuItem>
              <MenuItem value="Other">Other</MenuItem>
            </Select>
          </FormControl>

          <FormControl fullWidth sx={{ mb: 3 }}>
            <InputLabel>Industry</InputLabel>
            <Select
              value={industry}
              label="Industry"
              onChange={(e) => setIndustry(e.target.value)}
            >
              <MenuItem value="">None</MenuItem>
              <MenuItem value="technology">Technology</MenuItem>
              <MenuItem value="healthcare">Healthcare</MenuItem>
              <MenuItem value="finance">Finance</MenuItem>
              <MenuItem value="saas">SaaS</MenuItem>
              <MenuItem value="hr">Human Resources</MenuItem>
              <MenuItem value="other">Other</MenuItem>
            </Select>
          </FormControl>

          {/* Action Buttons */}
          <Box sx={{ display: 'flex', gap: 2 }}>
            <Button
              variant="contained"
              color="primary"
              onClick={handleUpload}
              disabled={!file || uploading || analyzing}
              fullWidth
            >
              {uploading ? (
                <>
                  <CircularProgress size={20} sx={{ mr: 1 }} />
                  Uploading...
                </>
              ) : analyzing ? (
                <>
                  <CircularProgress size={20} sx={{ mr: 1 }} />
                  Analyzing...
                </>
              ) : (
                'Upload and Analyze'
              )}
            </Button>

            <Button
              variant="outlined"
              onClick={() => navigate('/contracts')}
              disabled={uploading || analyzing}
            >
              Cancel
            </Button>
          </Box>

          {(uploading || analyzing) && (
            <Box sx={{ mt: 2 }}>
              <LinearProgress />
              <Typography variant="body2" color="textSecondary" sx={{ mt: 1 }}>
                {uploading
                  ? 'Uploading contract...'
                  : 'Analyzing contract (this may take a few minutes)...'}
              </Typography>
            </Box>
          )}
        </Box>
      </Paper>
    </Container>
  );
};

export default UploadContract;
