import api from './api';

interface AppointmentData {
  doctorId: number;
  dateTime: string;
  reason: string;
  notes?: string;
}

const appointmentService = {
  getAppointments: async () => {
    const response = await api.get('/appointments');
    return response.data;
  },

  getAppointmentById: async (id: number) => {
    const response = await api.get(`/appointments/${id}`);
    return response.data;
  },

  createAppointment: async (appointmentData: AppointmentData) => {
    const response = await api.post('/appointments', appointmentData);
    return response.data;
  },

  updateAppointment: async (id: number, appointmentData: Partial<AppointmentData>) => {
    const response = await api.put(`/appointments/${id}`, appointmentData);
    return response.data;
  },

  cancelAppointment: async (id: number) => {
    const response = await api.put(`/appointments/${id}/cancel`);
    return response.data;
  },

  getUpcomingAppointments: async () => {
    const response = await api.get('/appointments/upcoming');
    return response.data;
  },

  getPastAppointments: async () => {
    const response = await api.get('/appointments/past');
    return response.data;
  },

  getAvailableSlots: async (doctorId: number, date: string) => {
    const response = await api.get(`/appointments/available-slots`, {
      params: { doctorId, date },
    });
    return response.data;
  },

  rescheduleAppointment: async (id: number, newDateTime: string) => {
    const response = await api.put(`/appointments/${id}/reschedule`, { dateTime: newDateTime });
    return response.data;
  },
};

export default appointmentService;
