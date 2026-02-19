import api from './api';

interface SymptomCheckRequest {
  symptoms: string[];
  age?: number;
  gender?: string;
  medicalHistory?: string[];
}

interface PredictionRequest {
  symptoms: string[];
  patientAge?: number;
  patientGender?: string;
}

const aiService = {
  checkSymptoms: async (data: SymptomCheckRequest) => {
    const response = await api.post('/ai/symptom-check', data);
    return response.data;
  },

  getPrediction: async (data: PredictionRequest) => {
    const response = await api.post('/ai/predict', data);
    return response.data;
  },

  analyzeReport: async (reportText: string, reportType: string) => {
    const response = await api.post('/ai/analyze-report', { reportText, reportType });
    return response.data;
  },

  getHealthInsights: async (patientId: number) => {
    const response = await api.get(`/ai/health-insights/${patientId}`);
    return response.data;
  },

  analyzeImage: async (imageFile: File, imageType: string) => {
    const formData = new FormData();
    formData.append('file', imageFile);
    formData.append('imageType', imageType);

    const response = await api.post('/ai/analyze-image', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  chatWithBot: async (message: string, sessionId?: string) => {
    const response = await api.post('/ai/chat', { message, sessionId });
    return response.data;
  },

  checkDrugInteractions: async (medications: string[]) => {
    const response = await api.post('/ai/drug-interactions', { medications });
    return response.data;
  },

  getRiskAssessment: async (patientData: any) => {
    const response = await api.post('/ai/risk-assessment', patientData);
    return response.data;
  },
};

export default aiService;
