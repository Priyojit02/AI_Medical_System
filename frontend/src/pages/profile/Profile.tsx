import React, { useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  TextField,
  Button,
  Avatar,
  Tabs,
  Tab,
  Divider,
  Alert,
  Switch,
  FormControlLabel,
} from '@mui/material';
import {
  Person as PersonIcon,
  Lock as LockIcon,
  Notifications as NotificationsIcon,
  Save as SaveIcon,
} from '@mui/icons-material';
import { useFormik } from 'formik';
import * as yup from 'yup';

import { RootState, AppDispatch } from '../../store';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

const TabPanel: React.FC<TabPanelProps> = ({ children, value, index }) => (
  <div hidden={value !== index}>{value === index && <Box pt={3}>{children}</Box>}</div>
);

const profileValidationSchema = yup.object({
  firstName: yup.string().required('First name is required'),
  lastName: yup.string().required('Last name is required'),
  email: yup.string().email('Enter a valid email').required('Email is required'),
  phone: yup.string(),
  address: yup.string(),
});

const passwordValidationSchema = yup.object({
  currentPassword: yup.string().required('Current password is required'),
  newPassword: yup
    .string()
    .min(8, 'Password should be at least 8 characters')
    .required('New password is required'),
  confirmPassword: yup
    .string()
    .oneOf([yup.ref('newPassword')], 'Passwords must match')
    .required('Please confirm your password'),
});

const Profile: React.FC = () => {
  const { user } = useSelector((state: RootState) => state.auth);
  const [tabValue, setTabValue] = useState(0);
  const [saveSuccess, setSaveSuccess] = useState(false);

  const [notifications, setNotifications] = useState({
    emailNotifications: true,
    appointmentReminders: true,
    healthAlerts: true,
    newsletterUpdates: false,
  });

  const handleTabChange = (_: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
    setSaveSuccess(false);
  };

  const profileFormik = useFormik({
    initialValues: {
      firstName: user?.firstName || '',
      lastName: user?.lastName || '',
      email: user?.email || '',
      phone: '',
      address: '',
    },
    validationSchema: profileValidationSchema,
    onSubmit: async (values) => {
      // In production, this would call an API
      console.log('Profile update:', values);
      setSaveSuccess(true);
    },
  });

  const passwordFormik = useFormik({
    initialValues: {
      currentPassword: '',
      newPassword: '',
      confirmPassword: '',
    },
    validationSchema: passwordValidationSchema,
    onSubmit: async (values) => {
      // In production, this would call an API
      console.log('Password change:', values);
      setSaveSuccess(true);
      passwordFormik.resetForm();
    },
  });

  const handleNotificationChange = (key: string) => (event: React.ChangeEvent<HTMLInputElement>) => {
    setNotifications({
      ...notifications,
      [key]: event.target.checked,
    });
  };

  const handleSaveNotifications = () => {
    // In production, this would call an API
    console.log('Notification settings:', notifications);
    setSaveSuccess(true);
  };

  return (
    <Box>
      <Typography variant="h4" fontWeight="bold" gutterBottom>
        Profile Settings
      </Typography>

      <Grid container spacing={3}>
        {/* Profile Card */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Box display="flex" flexDirection="column" alignItems="center" textAlign="center">
                <Avatar sx={{ width: 100, height: 100, mb: 2, bgcolor: 'primary.main' }}>
                  <PersonIcon sx={{ fontSize: 50 }} />
                </Avatar>
                <Typography variant="h5">
                  {user?.firstName} {user?.lastName}
                </Typography>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  {user?.email}
                </Typography>
                <Typography
                  variant="caption"
                  sx={{
                    px: 2,
                    py: 0.5,
                    bgcolor: 'primary.light',
                    color: 'primary.contrastText',
                    borderRadius: 1,
                  }}
                >
                  {user?.role}
                </Typography>
                <Button variant="outlined" sx={{ mt: 3 }}>
                  Change Photo
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Settings Tabs */}
        <Grid item xs={12} md={8}>
          <Card>
            <Tabs value={tabValue} onChange={handleTabChange}>
              <Tab icon={<PersonIcon />} label="Profile" iconPosition="start" />
              <Tab icon={<LockIcon />} label="Security" iconPosition="start" />
              <Tab icon={<NotificationsIcon />} label="Notifications" iconPosition="start" />
            </Tabs>
            <Divider />
            <CardContent>
              {saveSuccess && (
                <Alert severity="success" sx={{ mb: 3 }} onClose={() => setSaveSuccess(false)}>
                  Settings saved successfully!
                </Alert>
              )}

              {/* Profile Tab */}
              <TabPanel value={tabValue} index={0}>
                <form onSubmit={profileFormik.handleSubmit}>
                  <Grid container spacing={3}>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        name="firstName"
                        label="First Name"
                        value={profileFormik.values.firstName}
                        onChange={profileFormik.handleChange}
                        onBlur={profileFormik.handleBlur}
                        error={
                          profileFormik.touched.firstName &&
                          Boolean(profileFormik.errors.firstName)
                        }
                        helperText={
                          profileFormik.touched.firstName && profileFormik.errors.firstName
                        }
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        name="lastName"
                        label="Last Name"
                        value={profileFormik.values.lastName}
                        onChange={profileFormik.handleChange}
                        onBlur={profileFormik.handleBlur}
                        error={
                          profileFormik.touched.lastName &&
                          Boolean(profileFormik.errors.lastName)
                        }
                        helperText={
                          profileFormik.touched.lastName && profileFormik.errors.lastName
                        }
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <TextField
                        fullWidth
                        name="email"
                        label="Email"
                        value={profileFormik.values.email}
                        onChange={profileFormik.handleChange}
                        onBlur={profileFormik.handleBlur}
                        error={
                          profileFormik.touched.email && Boolean(profileFormik.errors.email)
                        }
                        helperText={profileFormik.touched.email && profileFormik.errors.email}
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        name="phone"
                        label="Phone Number"
                        value={profileFormik.values.phone}
                        onChange={profileFormik.handleChange}
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <TextField
                        fullWidth
                        name="address"
                        label="Address"
                        value={profileFormik.values.address}
                        onChange={profileFormik.handleChange}
                        multiline
                        rows={2}
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <Button
                        type="submit"
                        variant="contained"
                        startIcon={<SaveIcon />}
                      >
                        Save Changes
                      </Button>
                    </Grid>
                  </Grid>
                </form>
              </TabPanel>

              {/* Security Tab */}
              <TabPanel value={tabValue} index={1}>
                <Typography variant="h6" gutterBottom>
                  Change Password
                </Typography>
                <form onSubmit={passwordFormik.handleSubmit}>
                  <Grid container spacing={3}>
                    <Grid item xs={12}>
                      <TextField
                        fullWidth
                        type="password"
                        name="currentPassword"
                        label="Current Password"
                        value={passwordFormik.values.currentPassword}
                        onChange={passwordFormik.handleChange}
                        onBlur={passwordFormik.handleBlur}
                        error={
                          passwordFormik.touched.currentPassword &&
                          Boolean(passwordFormik.errors.currentPassword)
                        }
                        helperText={
                          passwordFormik.touched.currentPassword &&
                          passwordFormik.errors.currentPassword
                        }
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        type="password"
                        name="newPassword"
                        label="New Password"
                        value={passwordFormik.values.newPassword}
                        onChange={passwordFormik.handleChange}
                        onBlur={passwordFormik.handleBlur}
                        error={
                          passwordFormik.touched.newPassword &&
                          Boolean(passwordFormik.errors.newPassword)
                        }
                        helperText={
                          passwordFormik.touched.newPassword &&
                          passwordFormik.errors.newPassword
                        }
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        type="password"
                        name="confirmPassword"
                        label="Confirm New Password"
                        value={passwordFormik.values.confirmPassword}
                        onChange={passwordFormik.handleChange}
                        onBlur={passwordFormik.handleBlur}
                        error={
                          passwordFormik.touched.confirmPassword &&
                          Boolean(passwordFormik.errors.confirmPassword)
                        }
                        helperText={
                          passwordFormik.touched.confirmPassword &&
                          passwordFormik.errors.confirmPassword
                        }
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <Button type="submit" variant="contained" startIcon={<LockIcon />}>
                        Update Password
                      </Button>
                    </Grid>
                  </Grid>
                </form>
              </TabPanel>

              {/* Notifications Tab */}
              <TabPanel value={tabValue} index={2}>
                <Typography variant="h6" gutterBottom>
                  Notification Preferences
                </Typography>
                <Box>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={notifications.emailNotifications}
                        onChange={handleNotificationChange('emailNotifications')}
                      />
                    }
                    label="Email Notifications"
                  />
                  <Typography variant="caption" color="text.secondary" display="block" ml={6} mb={2}>
                    Receive important updates via email
                  </Typography>

                  <FormControlLabel
                    control={
                      <Switch
                        checked={notifications.appointmentReminders}
                        onChange={handleNotificationChange('appointmentReminders')}
                      />
                    }
                    label="Appointment Reminders"
                  />
                  <Typography variant="caption" color="text.secondary" display="block" ml={6} mb={2}>
                    Get reminded before your scheduled appointments
                  </Typography>

                  <FormControlLabel
                    control={
                      <Switch
                        checked={notifications.healthAlerts}
                        onChange={handleNotificationChange('healthAlerts')}
                      />
                    }
                    label="Health Alerts"
                  />
                  <Typography variant="caption" color="text.secondary" display="block" ml={6} mb={2}>
                    Receive alerts about your health insights
                  </Typography>

                  <FormControlLabel
                    control={
                      <Switch
                        checked={notifications.newsletterUpdates}
                        onChange={handleNotificationChange('newsletterUpdates')}
                      />
                    }
                    label="Newsletter Updates"
                  />
                  <Typography variant="caption" color="text.secondary" display="block" ml={6} mb={2}>
                    Stay updated with health tips and news
                  </Typography>

                  <Button
                    variant="contained"
                    startIcon={<SaveIcon />}
                    onClick={handleSaveNotifications}
                    sx={{ mt: 2 }}
                  >
                    Save Preferences
                  </Button>
                </Box>
              </TabPanel>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Profile;
