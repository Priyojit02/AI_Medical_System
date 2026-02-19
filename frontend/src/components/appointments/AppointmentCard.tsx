import React from 'react';
import {
  Card,
  CardContent,
  CardActions,
  Typography,
  Chip,
  Button,
  Box,
  Avatar,
} from '@mui/material';
import {
  CalendarMonth as CalendarIcon,
  AccessTime as TimeIcon,
  Person as PersonIcon,
} from '@mui/icons-material';
import { format } from 'date-fns';

interface Appointment {
  id: number;
  doctorName: string;
  dateTime: string;
  status: 'SCHEDULED' | 'COMPLETED' | 'CANCELLED';
  reason: string;
}

interface AppointmentCardProps {
  appointment: Appointment;
  onCancel?: (id: number) => void;
  onReschedule?: (id: number) => void;
  onView?: (id: number) => void;
}

const statusColors: Record<string, 'success' | 'warning' | 'error' | 'default'> = {
  SCHEDULED: 'success',
  COMPLETED: 'default',
  CANCELLED: 'error',
};

const AppointmentCard: React.FC<AppointmentCardProps> = ({
  appointment,
  onCancel,
  onReschedule,
  onView,
}) => {
  const appointmentDate = new Date(appointment.dateTime);

  return (
    <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <CardContent sx={{ flexGrow: 1 }}>
        <Box display="flex" justifyContent="space-between" alignItems="flex-start" mb={2}>
          <Box display="flex" alignItems="center" gap={1}>
            <Avatar sx={{ bgcolor: 'primary.main' }}>
              <PersonIcon />
            </Avatar>
            <Typography variant="h6">{appointment.doctorName}</Typography>
          </Box>
          <Chip
            label={appointment.status}
            color={statusColors[appointment.status]}
            size="small"
          />
        </Box>

        <Box display="flex" alignItems="center" gap={1} mb={1}>
          <CalendarIcon fontSize="small" color="action" />
          <Typography variant="body2" color="text.secondary">
            {format(appointmentDate, 'EEEE, MMMM d, yyyy')}
          </Typography>
        </Box>

        <Box display="flex" alignItems="center" gap={1} mb={2}>
          <TimeIcon fontSize="small" color="action" />
          <Typography variant="body2" color="text.secondary">
            {format(appointmentDate, 'h:mm a')}
          </Typography>
        </Box>

        <Typography variant="body2" color="text.secondary">
          <strong>Reason:</strong> {appointment.reason}
        </Typography>
      </CardContent>

      <CardActions sx={{ justifyContent: 'flex-end', p: 2, pt: 0 }}>
        {appointment.status === 'SCHEDULED' && (
          <>
            {onReschedule && (
              <Button size="small" onClick={() => onReschedule(appointment.id)}>
                Reschedule
              </Button>
            )}
            {onCancel && (
              <Button
                size="small"
                color="error"
                onClick={() => onCancel(appointment.id)}
              >
                Cancel
              </Button>
            )}
          </>
        )}
        {onView && (
          <Button size="small" variant="contained" onClick={() => onView(appointment.id)}>
            View Details
          </Button>
        )}
      </CardActions>
    </Card>
  );
};

export default AppointmentCard;
