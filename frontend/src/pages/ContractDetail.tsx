import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import {
  Container,
  Typography,
  Box,
  Paper,
  Grid,
  Chip,
  Card,
  CardContent,
  Tabs,
  Tab,
  List,
  ListItem,
  ListItemText,
  Divider,
  Alert,
} from '@mui/material';
import api from '../services/api';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;
  return (
    <div hidden={value !== index} {...other}>
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );
}

const ContractDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [contract, setContract] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [tabValue, setTabValue] = useState(0);

  useEffect(() => {
    fetchContract();
  }, [id]);

  const fetchContract = async () => {
    try {
      const response = await api.get(`/contracts/${id}`);
      setContract(response.data);
    } catch (error) {
      console.error('Error fetching contract:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Container>
        <Typography>Loading contract...</Typography>
      </Container>
    );
  }

  if (!contract) {
    return (
      <Container>
        <Typography>Contract not found</Typography>
      </Container>
    );
  }

  return (
    <Container maxWidth="xl">
      <Typography variant="h4" gutterBottom>
        {contract.title}
      </Typography>

      {/* Summary Cards */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Risk Score
              </Typography>
              <Typography variant="h3">
                {contract.risk_score?.toFixed(1) || 'N/A'}
              </Typography>
              {contract.risk_level && (
                <Chip
                  label={contract.risk_level}
                  color={
                    contract.risk_level === 'critical' || contract.risk_level === 'high'
                      ? 'error'
                      : contract.risk_level === 'medium'
                      ? 'warning'
                      : 'success'
                  }
                  sx={{ mt: 1 }}
                />
              )}
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Compliance Score
              </Typography>
              <Typography variant="h3">
                {contract.compliance_score?.toFixed(1) || 'N/A'}%
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Clauses
              </Typography>
              <Typography variant="h3">{contract.clauses?.length || 0}</Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Risks Found
              </Typography>
              <Typography variant="h3">{contract.risks?.length || 0}</Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Tabs */}
      <Paper>
        <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)}>
          <Tab label="Overview" />
          <Tab label="Clauses" />
          <Tab label="Risks" />
          <Tab label="Compliance" />
          <Tab label="Sections" />
        </Tabs>

        {/* Overview Tab */}
        <TabPanel value={tabValue} index={0}>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Contract Information
              </Typography>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="textSecondary">
                  Document Type
                </Typography>
                <Typography variant="body1">
                  {contract.document_type || 'N/A'}
                </Typography>
              </Box>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="textSecondary">
                  Parties
                </Typography>
                <Typography variant="body1">
                  {contract.party_a || 'N/A'} ↔ {contract.party_b || 'N/A'}
                </Typography>
              </Box>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="textSecondary">
                  Jurisdiction
                </Typography>
                <Typography variant="body1">{contract.jurisdiction || 'N/A'}</Typography>
              </Box>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="textSecondary">
                  Industry
                </Typography>
                <Typography variant="body1">{contract.industry || 'N/A'}</Typography>
              </Box>
            </Grid>

            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Analysis Summary
              </Typography>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="textSecondary">
                  Status
                </Typography>
                <Chip label={contract.status} size="small" sx={{ mt: 0.5 }} />
              </Box>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="textSecondary">
                  OCR Performed
                </Typography>
                <Typography variant="body1">
                  {contract.ocr_performed ? 'Yes' : 'No'}
                </Typography>
              </Box>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="textSecondary">
                  Analyzed At
                </Typography>
                <Typography variant="body1">
                  {contract.analyzed_at
                    ? new Date(contract.analyzed_at).toLocaleString()
                    : 'Not yet analyzed'}
                </Typography>
              </Box>
            </Grid>
          </Grid>
        </TabPanel>

        {/* Clauses Tab */}
        <TabPanel value={tabValue} index={1}>
          <Typography variant="h6" gutterBottom>
            Extracted Clauses
          </Typography>
          <List>
            {contract.clauses?.map((clause: any) => (
              <React.Fragment key={clause.id}>
                <ListItem>
                  <ListItemText
                    primary={
                      <Box>
                        <Chip label={clause.category} size="small" sx={{ mr: 1 }} />
                        {clause.is_risky && (
                          <Chip label="Risky" color="error" size="small" />
                        )}
                      </Box>
                    }
                    secondary={clause.content.substring(0, 200) + '...'}
                  />
                </ListItem>
                <Divider />
              </React.Fragment>
            ))}
          </List>
        </TabPanel>

        {/* Risks Tab */}
        <TabPanel value={tabValue} index={2}>
          <Typography variant="h6" gutterBottom>
            Identified Risks
          </Typography>
          {contract.risks?.map((risk: any) => (
            <Alert severity={risk.risk_level === 'critical' ? 'error' : 'warning'} sx={{ mb: 2 }} key={risk.id}>
              <Typography variant="h6">{risk.title}</Typography>
              <Typography variant="body2">{risk.description}</Typography>
              {risk.recommendation && (
                <Box sx={{ mt: 1 }}>
                  <Typography variant="body2" fontWeight="bold">
                    Recommendation:
                  </Typography>
                  <Typography variant="body2">{risk.recommendation}</Typography>
                </Box>
              )}
            </Alert>
          ))}
        </TabPanel>

        {/* Compliance Tab */}
        <TabPanel value={tabValue} index={3}>
          <Typography variant="h6" gutterBottom>
            Compliance Checks
          </Typography>
          <List>
            {contract.compliance_checks?.map((check: any) => (
              <React.Fragment key={check.id}>
                <ListItem>
                  <ListItemText
                    primary={
                      <Box>
                        <Chip
                          label={check.passed ? 'Passed' : 'Failed'}
                          color={check.passed ? 'success' : 'error'}
                          size="small"
                          sx={{ mr: 1 }}
                        />
                        <Chip label={check.framework} size="small" sx={{ mr: 1 }} />
                        {check.rule_name}
                      </Box>
                    }
                    secondary={check.finding}
                  />
                </ListItem>
                <Divider />
              </React.Fragment>
            ))}
          </List>
        </TabPanel>

        {/* Sections Tab */}
        <TabPanel value={tabValue} index={4}>
          <Typography variant="h6" gutterBottom>
            Document Sections
          </Typography>
          {contract.sections?.map((section: any) => (
            <Paper key={section.id} sx={{ p: 2, mb: 2 }}>
              <Typography variant="h6" gutterBottom>
                {section.section_type.replace('_', ' ').toUpperCase()}
              </Typography>
              <Typography variant="body2">{section.content}</Typography>
            </Paper>
          ))}
        </TabPanel>
      </Paper>
    </Container>
  );
};

export default ContractDetail;
