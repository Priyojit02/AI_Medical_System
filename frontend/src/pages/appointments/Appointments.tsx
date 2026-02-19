import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  Box,
  Typography,
  Grid,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Tabs,
  Tab,
} from '@mui/material';
import { Add as AddIcon } from '@mui/icons-material';
import { DateTimePicker } from '@mui/x-date-pickers/DateTimePicker';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import { AdapterDateFns } from '@mui/x-date-pickers/AdapterDateFns';

import { RootState, AppDispatch } from '../../store';
import { fetchAppointments, createAppointment, cancelAppointment } from '../../store/slices/appointmentSlice';
import AppointmentCard from '../../components/appointments/AppointmentCard';
import LoadingSpinner from '../../components/common/LoadingSpinner';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

const TabPanel: React.FC<TabPanelProps> = ({ children, value, index }) => (
  <div hidden={value !== index}>{value === index && <Box pt={3}>{children}</Box>}</div>
);

const Appointments: React.FC = () => {
  const dispatch = useDispatch<AppDispatch>();
  const { appointments, isLoading } = useSelector((state: RootState) => state.appointment);

  const [tabValue, setTabValue] = useState(0);
  const [openDialog, setOpenDialog] = useState(false);
  const [formData, setFormData] = useState({
    doctorId: '',
    dateTime: new Date(),
    reason: '',
    notes: '',
  });

  useEffect(() => {
    dispatch(fetchAppointments());
  }, [dispatch]);

  const upcomingAppointments = appointments.filter((a) => a.status === 'SCHEDULED');
  const pastAppointments = appointments.filter((a) => a.status === 'COMPLETED');
  const cancelledAppointments = appointments.filter((a) => a.status === 'CANCELLED');

  const handleTabChange = (_: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
  };

  const handleOpenDialog = () => {
    setOpenDialog(true);
  };

  const handleCloseDialog = () => {
    setOpenDialog(false);
    setFormData({ doctorId: '', dateTime: new Date(), reason: '', notes: '' });
  };

  const handleSubmit = async () => {
    await dispatch(
      createAppointment({
        doctorId: parseInt(formData.doctorId),
        dateTime: formData.dateTime.toISOString(),
        reason: formData.reason,
        notes: formData.notes,
      })
    );
    handleCloseDialog();
  };

  const handleCancel = async (id: number) => {
    if (window.confirm('Are you sure you want to cancel this appointment?')) {
      await dispatch(cancelAppointment(id));
    }
  };

  if (isLoading) {
    return <LoadingSpinner message="Loading appointments..." />;
  }

  return (
    <LocalizationProvider dateAdapter={AdapterDateFns}>
      <Box>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
          <Typography variant="h4" fontWeight="bold">
            Appointments
          </Typography>
          <Button variant="contained" startIcon={<AddIcon />} onClick={handleOpenDialog}>
            Book Appointment
          </Button>
        </Box>

        <Tabs value={tabValue} onChange={handleTabChange}>
          <Tab label={`Upcoming (${upcomingAppointments.length})`} />
          <Tab label={`Past (${pastAppointments.length})`} />
          <Tab label={`Cancelled (${cancelledAppointments.length})`} />
        </Tabs>

        <TabPanel value={tabValue} index={0}>
          {upcomingAppointments.length > 0 ? (
            <Grid container spacing={3}>
              {upcomingAppointments.map((appointment) => (
                <Grid item xs={12} md={6} lg={4} key={appointment.id}>
                  <AppointmentCard
                    appointment={appointment}
                    onCancel={handleCancel}
                  />
                </Grid>
              ))}
            </Grid>
          ) : (
            <Box textAlign="center" py={8}>
              <Typography color="text.secondary" gutterBottom>
                No upcoming appointments
              </Typography>
              <Button variant="contained" onClick={handleOpenDialog}>
                Book Your First Appointment
              </Button>
            </Box>
          )}
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          {pastAppointments.length > 0 ? (
            <Grid container spacing={3}>
              {pastAppointments.map((appointment) => (
                <Grid item xs={12} md={6} lg={4} key={appointment.id}>
                  <AppointmentCard appointment={appointment} />
                </Grid>
              ))}
            </Grid>
          ) : (
            <Box textAlign="center" py={8}>
              <Typography color="text.secondary">No past appointments</Typography>
            </Box>
          )}
        </TabPanel>

        <TabPanel value={tabValue} index={2}>
          {cancelledAppointments.length > 0 ? (
            <Grid container spacing={3}>
              {cancelledAppointments.map((appointment) => (
                <Grid item xs={12} md={6} lg={4} key={appointment.id}>
                  <AppointmentCard appointment={appointment} />
                </Grid>
              ))}
            </Grid>
          ) : (
            <Box textAlign="center" py={8}>
              <Typography color="text.secondary">No cancelled appointments</Typography>
            </Box>
          )}
        </TabPanel>

        {/* Book Appointment Dialog */}
        <Dialog open={openDialog} onClose={handleCloseDialog} maxWidth="sm" fullWidth>
          <DialogTitle>Book New Appointment</DialogTitle>
          <DialogContent>
            <Box sx={{ pt: 2 }}>
              <FormControl fullWidth sx={{ mb: 3 }}>
                <InputLabel>Select Doctor</InputLabel>
                <Select
                  value={formData.doctorId}
                  label="Select Doctor"
                  onChange={(e) => setFormData({ ...formData, doctorId: e.target.value })}
                >
                  <MenuItem value="1">Dr. Smith - General Practice</MenuItem>
                  <MenuItem value="2">Dr. Johnson - Cardiology</MenuItem>
                  <MenuItem value="3">Dr. Williams - Dermatology</MenuItem>
                </Select>
              </FormControl>

              <DateTimePicker
                label="Date & Time"
                value={formData.dateTime}
                onChange={(newValue) =>
                  setFormData({ ...formData, dateTime: newValue || new Date() })
                }
                slotProps={{
                  textField: { fullWidth: true, sx: { mb: 3 } },
                }}
              />

              <TextField
                fullWidth
                label="Reason for Visit"
                value={formData.reason}
                onChange={(e) => setFormData({ ...formData, reason: e.target.value })}
                sx={{ mb: 3 }}
              />

              <TextField
                fullWidth
                label="Additional Notes"
                value={formData.notes}
                onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                multiline
                rows={3}
              />
            </Box>
          </DialogContent>
          <DialogActions>
            <Button onClick={handleCloseDialog}>Cancel</Button>
            <Button
              variant="contained"
              onClick={handleSubmit}
              disabled={!formData.doctorId || !formData.reason}
            >
              Book Appointment
            </Button>
          </DialogActions>
        </Dialog>
      </Box>
    </LocalizationProvider>
  );
};

export default Appointments;
