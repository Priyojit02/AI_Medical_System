import React from 'react';
import { Box, Typography, Card, CardContent, Grid, Avatar, Chip } from '@mui/material';
import { useSelector } from 'react-redux';
import { RootState } from '../../store';
import {
  Person as PersonIcon,
  CalendarMonth as CalendarIcon,
  MedicalServices as MedicalIcon,
} from '@mui/icons-material';

const PatientDashboard: React.FC = () => {
  const { user } = useSelector((state: RootState) => state.auth);

  return (
    <Box>
      <Typography variant="h4" fontWeight="bold" gutterBottom>
        Patient Dashboard
      </Typography>

      <Grid container spacing={3}>
        {/* Patient Profile Card */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Box display="flex" flexDirection="column" alignItems="center" textAlign="center">
                <Avatar sx={{ width: 80, height: 80, mb: 2, bgcolor: 'primary.main' }}>
                  <PersonIcon sx={{ fontSize: 40 }} />
                </Avatar>
                <Typography variant="h6">
                  {user?.firstName} {user?.lastName}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {user?.email}
                </Typography>
                <Chip label="Patient" color="primary" sx={{ mt: 1 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Health Summary */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Health Summary
              </Typography>
              <Grid container spacing={2}>
                <Grid item xs={6} md={3}>
                  <Box textAlign="center" p={2} bgcolor="success.light" borderRadius={2}>
                    <Typography variant="h4" color="success.dark">
                      98%
                    </Typography>
                    <Typography variant="caption">Health Score</Typography>
                  </Box>
                </Grid>
                <Grid item xs={6} md={3}>
                  <Box textAlign="center" p={2} bgcolor="info.light" borderRadius={2}>
                    <Typography variant="h4" color="info.dark">
                      3
                    </Typography>
                    <Typography variant="caption">Appointments</Typography>
                  </Box>
                </Grid>
                <Grid item xs={6} md={3}>
                  <Box textAlign="center" p={2} bgcolor="warning.light" borderRadius={2}>
                    <Typography variant="h4" color="warning.dark">
                      2
                    </Typography>
                    <Typography variant="caption">Prescriptions</Typography>
                  </Box>
                </Grid>
                <Grid item xs={6} md={3}>
                  <Box textAlign="center" p={2} bgcolor="secondary.light" borderRadius={2}>
                    <Typography variant="h4" color="secondary.dark">
                      5
                    </Typography>
                    <Typography variant="caption">Records</Typography>
                  </Box>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Recent Activity */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Recent Activity
              </Typography>
              <Box display="flex" alignItems="center" gap={2} py={1}>
                <Avatar sx={{ bgcolor: 'primary.main' }}>
                  <CalendarIcon />
                </Avatar>
                <Box>
                  <Typography variant="body1">Appointment Scheduled</Typography>
                  <Typography variant="caption" color="text.secondary">
                    Dr. Smith - General Checkup - Tomorrow at 10:00 AM
                  </Typography>
                </Box>
              </Box>
              <Box display="flex" alignItems="center" gap={2} py={1}>
                <Avatar sx={{ bgcolor: 'success.main' }}>
                  <MedicalIcon />
                </Avatar>
                <Box>
                  <Typography variant="body1">Lab Results Available</Typography>
                  <Typography variant="caption" color="text.secondary">
                    Blood work results from last visit are now available
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default PatientDashboard;
