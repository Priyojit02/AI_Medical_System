import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Tabs,
  Tab,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Chip,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  IconButton,
} from '@mui/material';
import {
  Description as DescriptionIcon,
  LocalHospital as HospitalIcon,
  Science as ScienceIcon,
  Close as CloseIcon,
} from '@mui/icons-material';

import { RootState, AppDispatch } from '../../store';
import { fetchMedicalRecords } from '../../store/slices/patientSlice';
import LoadingSpinner from '../../components/common/LoadingSpinner';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

const TabPanel: React.FC<TabPanelProps> = ({ children, value, index }) => (
  <div hidden={value !== index}>{value === index && <Box pt={3}>{children}</Box>}</div>
);

const MedicalRecords: React.FC = () => {
  const dispatch = useDispatch<AppDispatch>();
  const { records, isLoading } = useSelector((state: RootState) => state.patient);

  const [tabValue, setTabValue] = useState(0);
  const [selectedRecord, setSelectedRecord] = useState<any>(null);
  const [openDialog, setOpenDialog] = useState(false);

  useEffect(() => {
    dispatch(fetchMedicalRecords());
  }, [dispatch]);

  const handleTabChange = (_: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
  };

  const handleViewRecord = (record: any) => {
    setSelectedRecord(record);
    setOpenDialog(true);
  };

  const handleCloseDialog = () => {
    setOpenDialog(false);
    setSelectedRecord(null);
  };

  // Mock data for demonstration
  const mockRecords = {
    visits: [
      { id: 1, date: '2024-01-15', doctor: 'Dr. Smith', diagnosis: 'Common Cold', notes: 'Rest and fluids recommended' },
      { id: 2, date: '2024-01-02', doctor: 'Dr. Johnson', diagnosis: 'Annual Checkup', notes: 'All vitals normal' },
    ],
    labResults: [
      { id: 1, date: '2024-01-10', test: 'Complete Blood Count', status: 'Normal', lab: 'City Lab' },
      { id: 2, date: '2024-01-05', test: 'Lipid Panel', status: 'Borderline', lab: 'City Lab' },
    ],
    prescriptions: [
      { id: 1, date: '2024-01-15', medication: 'Acetaminophen', dosage: '500mg', frequency: 'Every 6 hours' },
      { id: 2, date: '2024-01-02', medication: 'Vitamin D', dosage: '1000IU', frequency: 'Daily' },
    ],
  };

  if (isLoading) {
    return <LoadingSpinner message="Loading medical records..." />;
  }

  return (
    <Box>
      <Typography variant="h4" fontWeight="bold" gutterBottom>
        Medical Records
      </Typography>

      <Tabs value={tabValue} onChange={handleTabChange}>
        <Tab label="Visit History" icon={<HospitalIcon />} iconPosition="start" />
        <Tab label="Lab Results" icon={<ScienceIcon />} iconPosition="start" />
        <Tab label="Prescriptions" icon={<DescriptionIcon />} iconPosition="start" />
      </Tabs>

      {/* Visit History */}
      <TabPanel value={tabValue} index={0}>
        <Grid container spacing={3}>
          {mockRecords.visits.map((visit) => (
            <Grid item xs={12} md={6} key={visit.id}>
              <Card>
                <CardContent>
                  <Box display="flex" justifyContent="space-between" alignItems="start">
                    <Box>
                      <Typography variant="h6">{visit.diagnosis}</Typography>
                      <Typography variant="body2" color="text.secondary">
                        {visit.doctor} • {visit.date}
                      </Typography>
                    </Box>
                    <Chip label="Completed" size="small" color="success" />
                  </Box>
                  <Typography variant="body2" sx={{ mt: 2 }}>
                    {visit.notes}
                  </Typography>
                  <Button size="small" sx={{ mt: 2 }} onClick={() => handleViewRecord(visit)}>
                    View Details
                  </Button>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      </TabPanel>

      {/* Lab Results */}
      <TabPanel value={tabValue} index={1}>
        <Card>
          <List>
            {mockRecords.labResults.map((lab, index) => (
              <ListItem
                key={lab.id}
                divider={index < mockRecords.labResults.length - 1}
                secondaryAction={
                  <Box display="flex" alignItems="center" gap={1}>
                    <Chip
                      label={lab.status}
                      size="small"
                      color={lab.status === 'Normal' ? 'success' : 'warning'}
                    />
                    <Button size="small" onClick={() => handleViewRecord(lab)}>
                      View
                    </Button>
                  </Box>
                }
              >
                <ListItemIcon>
                  <ScienceIcon color="primary" />
                </ListItemIcon>
                <ListItemText
                  primary={lab.test}
                  secondary={`${lab.date} • ${lab.lab}`}
                />
              </ListItem>
            ))}
          </List>
        </Card>
      </TabPanel>

      {/* Prescriptions */}
      <TabPanel value={tabValue} index={2}>
        <Card>
          <List>
            {mockRecords.prescriptions.map((rx, index) => (
              <ListItem
                key={rx.id}
                divider={index < mockRecords.prescriptions.length - 1}
                secondaryAction={
                  <Button size="small" variant="outlined">
                    Refill
                  </Button>
                }
              >
                <ListItemIcon>
                  <DescriptionIcon color="primary" />
                </ListItemIcon>
                <ListItemText
                  primary={`${rx.medication} ${rx.dosage}`}
                  secondary={`${rx.frequency} • Prescribed: ${rx.date}`}
                />
              </ListItem>
            ))}
          </List>
        </Card>
      </TabPanel>

      {/* Record Detail Dialog */}
      <Dialog open={openDialog} onClose={handleCloseDialog} maxWidth="md" fullWidth>
        <DialogTitle>
          Record Details
          <IconButton
            onClick={handleCloseDialog}
            sx={{ position: 'absolute', right: 8, top: 8 }}
          >
            <CloseIcon />
          </IconButton>
        </DialogTitle>
        <DialogContent>
          {selectedRecord && (
            <Box>
              <Typography variant="body1">
                <pre>{JSON.stringify(selectedRecord, null, 2)}</pre>
              </Typography>
            </Box>
          )}
        </DialogContent>
      </Dialog>
    </Box>
  );
};

export default MedicalRecords;
