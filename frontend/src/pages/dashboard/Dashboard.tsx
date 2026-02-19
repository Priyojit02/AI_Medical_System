import React, { useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  Button,
  Avatar,
  List,
  ListItem,
  ListItemAvatar,
  ListItemText,
  Chip,
  Divider,
} from '@mui/material';
import {
  CalendarMonth as CalendarIcon,
  HealthAndSafety as HealthIcon,
  TrendingUp as TrendingUpIcon,
  Notifications as NotificationIcon,
  ArrowForward as ArrowIcon,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';

import { RootState, AppDispatch } from '../../store';
import { fetchAppointments } from '../../store/slices/appointmentSlice';
import LoadingSpinner from '../../components/common/LoadingSpinner';

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch<AppDispatch>();
  const { user } = useSelector((state: RootState) => state.auth);
  const { appointments, isLoading } = useSelector((state: RootState) => state.appointment);

  useEffect(() => {
    dispatch(fetchAppointments());
  }, [dispatch]);

  const upcomingAppointments = appointments
    .filter((a) => a.status === 'SCHEDULED')
    .slice(0, 3);

  const StatCard: React.FC<{
    title: string;
    value: string | number;
    icon: React.ReactNode;
    color: string;
  }> = ({ title, value, icon, color }) => (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="flex-start">
          <Box>
            <Typography variant="body2" color="text.secondary" gutterBottom>
              {title}
            </Typography>
            <Typography variant="h4" fontWeight="bold">
              {value}
            </Typography>
          </Box>
          <Avatar sx={{ bgcolor: color, width: 56, height: 56 }}>{icon}</Avatar>
        </Box>
      </CardContent>
    </Card>
  );

  if (isLoading) {
    return <LoadingSpinner message="Loading dashboard..." />;
  }

  return (
    <Box>
      {/* Welcome Header */}
      <Box mb={4}>
        <Typography variant="h4" fontWeight="bold" gutterBottom>
          Welcome back, {user?.firstName}!
        </Typography>
        <Typography variant="body1" color="text.secondary">
          Here's an overview of your health dashboard
        </Typography>
      </Box>

      {/* Stats Cards */}
      <Grid container spacing={3} mb={4}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Upcoming Appointments"
            value={upcomingAppointments.length}
            icon={<CalendarIcon />}
            color="#1976d2"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Health Score"
            value="85%"
            icon={<HealthIcon />}
            color="#2e7d32"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Active Goals"
            value={3}
            icon={<TrendingUpIcon />}
            color="#ed6c02"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Notifications"
            value={5}
            icon={<NotificationIcon />}
            color="#9c27b0"
          />
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        {/* Upcoming Appointments */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                <Typography variant="h6">Upcoming Appointments</Typography>
                <Button
                  endIcon={<ArrowIcon />}
                  onClick={() => navigate('/appointments')}
                >
                  View All
                </Button>
              </Box>
              {upcomingAppointments.length > 0 ? (
                <List>
                  {upcomingAppointments.map((appointment, index) => (
                    <React.Fragment key={appointment.id}>
                      <ListItem alignItems="flex-start">
                        <ListItemAvatar>
                          <Avatar sx={{ bgcolor: 'primary.main' }}>
                            <CalendarIcon />
                          </Avatar>
                        </ListItemAvatar>
                        <ListItemText
                          primary={appointment.doctorName || 'Doctor'}
                          secondary={
                            <>
                              <Typography variant="body2" component="span">
                                {new Date(appointment.dateTime).toLocaleDateString()} at{' '}
                                {new Date(appointment.dateTime).toLocaleTimeString([], {
                                  hour: '2-digit',
                                  minute: '2-digit',
                                })}
                              </Typography>
                              <br />
                              <Typography variant="caption" color="text.secondary">
                                {appointment.reason}
                              </Typography>
                            </>
                          }
                        />
                        <Chip label="Scheduled" size="small" color="success" />
                      </ListItem>
                      {index < upcomingAppointments.length - 1 && <Divider variant="inset" />}
                    </React.Fragment>
                  ))}
                </List>
              ) : (
                <Box textAlign="center" py={4}>
                  <Typography color="text.secondary">No upcoming appointments</Typography>
                  <Button
                    variant="contained"
                    sx={{ mt: 2 }}
                    onClick={() => navigate('/appointments')}
                  >
                    Book Appointment
                  </Button>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Quick Actions */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Quick Actions
              </Typography>
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <Button
                    fullWidth
                    variant="outlined"
                    size="large"
                    startIcon={<HealthIcon />}
                    onClick={() => navigate('/symptom-checker')}
                    sx={{ py: 2 }}
                  >
                    Check Symptoms
                  </Button>
                </Grid>
                <Grid item xs={6}>
                  <Button
                    fullWidth
                    variant="outlined"
                    size="large"
                    startIcon={<CalendarIcon />}
                    onClick={() => navigate('/appointments')}
                    sx={{ py: 2 }}
                  >
                    Book Appointment
                  </Button>
                </Grid>
                <Grid item xs={6}>
                  <Button
                    fullWidth
                    variant="outlined"
                    size="large"
                    startIcon={<TrendingUpIcon />}
                    onClick={() => navigate('/health-insights')}
                    sx={{ py: 2 }}
                  >
                    Health Insights
                  </Button>
                </Grid>
                <Grid item xs={6}>
                  <Button
                    fullWidth
                    variant="outlined"
                    size="large"
                    startIcon={<NotificationIcon />}
                    onClick={() => navigate('/records')}
                    sx={{ py: 2 }}
                  >
                    Medical Records
                  </Button>
                </Grid>
              </Grid>
            </CardContent>
          </Card>

          {/* Health Tips */}
          <Card sx={{ mt: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Daily Health Tip
              </Typography>
              <Typography variant="body2" color="text.secondary">
                💧 Stay hydrated! Aim to drink at least 8 glasses of water today. Proper
                hydration improves energy levels, brain function, and overall health.
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;
