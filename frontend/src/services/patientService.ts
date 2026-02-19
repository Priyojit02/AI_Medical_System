import api from './api';

const patientService = {
  getProfile: async () => {
    const response = await api.get('/patients/profile');
    return response.data;
  },

  updateProfile: async (profileData: any) => {
    const response = await api.put('/patients/profile', profileData);
    return response.data;
  },

  getMedicalRecords: async () => {
    const response = await api.get('/medical-records');
    return response.data;
  },

  getMedicalRecordById: async (id: number) => {
    const response = await api.get(`/medical-records/${id}`);
    return response.data;
  },

  getPrescriptions: async () => {
    const response = await api.get('/patients/prescriptions');
    return response.data;
  },

  getVitals: async () => {
    const response = await api.get('/patients/vitals');
    return response.data;
  },

  addVitals: async (vitalsData: any) => {
    const response = await api.post('/patients/vitals', vitalsData);
    return response.data;
  },

  getLabResults: async () => {
    const response = await api.get('/patients/lab-results');
    return response.data;
  },

  getDoctors: async () => {
    const response = await api.get('/doctors');
    return response.data;
  },

  getDoctorById: async (id: number) => {
    const response = await api.get(`/doctors/${id}`);
    return response.data;
  },

  searchDoctors: async (params: { specialization?: string; name?: string }) => {
    const response = await api.get('/doctors/search', { params });
    return response.data;
  },
};

export default patientService;
