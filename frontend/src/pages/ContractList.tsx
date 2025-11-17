import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useSelector, useDispatch } from 'react-redux';
import {
  Container,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  Button,
  Box,
} from '@mui/material';
import { RootState, AppDispatch } from '../store';
import { fetchContracts } from '../store/contractsSlice';

const getRiskColor = (riskLevel: string) => {
  switch (riskLevel) {
    case 'low':
      return 'success';
    case 'medium':
      return 'warning';
    case 'high':
      return 'error';
    case 'critical':
      return 'error';
    default:
      return 'default';
  }
};

const ContractList: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch<AppDispatch>();
  const { contracts, loading } = useSelector((state: RootState) => state.contracts);

  useEffect(() => {
    dispatch(fetchContracts());
  }, [dispatch]);

  if (loading) {
    return (
      <Container>
        <Typography>Loading contracts...</Typography>
      </Container>
    );
  }

  return (
    <Container maxWidth="xl">
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
        <Typography variant="h4">Contracts</Typography>
        <Button
          variant="contained"
          color="primary"
          onClick={() => navigate('/upload')}
        >
          Upload New Contract
        </Button>
      </Box>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>ID</TableCell>
              <TableCell>Title</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Risk Score</TableCell>
              <TableCell>Risk Level</TableCell>
              <TableCell>Compliance Score</TableCell>
              <TableCell>Created At</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {contracts.map((contract) => (
              <TableRow
                key={contract.id}
                sx={{ '&:hover': { backgroundColor: '#f5f5f5', cursor: 'pointer' } }}
                onClick={() => navigate(`/contracts/${contract.id}`)}
              >
                <TableCell>{contract.id}</TableCell>
                <TableCell>{contract.title}</TableCell>
                <TableCell>
                  <Chip label={contract.status} size="small" />
                </TableCell>
                <TableCell>
                  {contract.risk_score?.toFixed(1) || 'N/A'}
                </TableCell>
                <TableCell>
                  {contract.risk_level && (
                    <Chip
                      label={contract.risk_level}
                      color={getRiskColor(contract.risk_level)}
                      size="small"
                    />
                  )}
                </TableCell>
                <TableCell>
                  {contract.compliance_score?.toFixed(1) || 'N/A'}
                </TableCell>
                <TableCell>
                  {new Date(contract.created_at).toLocaleDateString()}
                </TableCell>
                <TableCell>
                  <Button
                    size="small"
                    variant="outlined"
                    onClick={(e) => {
                      e.stopPropagation();
                      navigate(`/contracts/${contract.id}`);
                    }}
                  >
                    View
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      {contracts.length === 0 && (
        <Box sx={{ textAlign: 'center', mt: 4 }}>
          <Typography variant="h6" color="textSecondary">
            No contracts found
          </Typography>
          <Button
            variant="contained"
            color="primary"
            sx={{ mt: 2 }}
            onClick={() => navigate('/upload')}
          >
            Upload Your First Contract
          </Button>
        </Box>
      )}
    </Container>
  );
};

export default ContractList;
