import React, { useState } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  TextField,
  Button,
  Chip,
  Grid,
  Autocomplete,
  Stepper,
  Step,
  StepLabel,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Alert,
} from '@mui/material';
import { Send as SendIcon, Refresh as RefreshIcon } from '@mui/icons-material';

import aiService from '../../services/aiService';
import SymptomResult from '../../components/ai/SymptomResult';
import LoadingSpinner from '../../components/common/LoadingSpinner';

const commonSymptoms = [
  'Headache',
  'Fever',
  'Cough',
  'Fatigue',
  'Nausea',
  'Dizziness',
  'Chest Pain',
  'Shortness of Breath',
  'Abdominal Pain',
  'Back Pain',
  'Sore Throat',
  'Runny Nose',
  'Body Aches',
  'Loss of Appetite',
  'Vomiting',
];

const steps = ['Enter Symptoms', 'Additional Information', 'View Results'];

const SymptomChecker: React.FC = () => {
  const [activeStep, setActiveStep] = useState(0);
  const [symptoms, setSymptoms] = useState<string[]>([]);
  const [customSymptom, setCustomSymptom] = useState('');
  const [age, setAge] = useState('');
  const [gender, setGender] = useState('');
  const [duration, setDuration] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const handleAddSymptom = (symptom: string) => {
    if (symptom && !symptoms.includes(symptom)) {
      setSymptoms([...symptoms, symptom]);
    }
  };

  const handleRemoveSymptom = (symptom: string) => {
    setSymptoms(symptoms.filter((s) => s !== symptom));
  };

  const handleAddCustomSymptom = () => {
    if (customSymptom.trim()) {
      handleAddSymptom(customSymptom.trim());
      setCustomSymptom('');
    }
  };

  const handleNext = () => {
    setActiveStep((prev) => prev + 1);
  };

  const handleBack = () => {
    setActiveStep((prev) => prev - 1);
  };

  const handleSubmit = async () => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await aiService.checkSymptoms({
        symptoms,
        age: age ? parseInt(age) : undefined,
        gender: gender || undefined,
      });

      setResults(response);
      handleNext();
    } catch (err: any) {
      setError(err.response?.data?.message || 'Failed to analyze symptoms. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setActiveStep(0);
    setSymptoms([]);
    setAge('');
    setGender('');
    setDuration('');
    setResults(null);
    setError(null);
  };

  const renderStepContent = () => {
    switch (activeStep) {
      case 0:
        return (
          <Box>
            <Typography variant="h6" gutterBottom>
              What symptoms are you experiencing?
            </Typography>
            <Typography variant="body2" color="text.secondary" mb={3}>
              Select from common symptoms or add your own
            </Typography>

            <Grid container spacing={1} mb={3}>
              {commonSymptoms.map((symptom) => (
                <Grid item key={symptom}>
                  <Chip
                    label={symptom}
                    onClick={() => handleAddSymptom(symptom)}
                    color={symptoms.includes(symptom) ? 'primary' : 'default'}
                    variant={symptoms.includes(symptom) ? 'filled' : 'outlined'}
                  />
                </Grid>
              ))}
            </Grid>

            <Box display="flex" gap={2} mb={3}>
              <TextField
                fullWidth
                label="Add custom symptom"
                value={customSymptom}
                onChange={(e) => setCustomSymptom(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleAddCustomSymptom()}
              />
              <Button variant="outlined" onClick={handleAddCustomSymptom}>
                Add
              </Button>
            </Box>

            {symptoms.length > 0 && (
              <Box>
                <Typography variant="subtitle2" gutterBottom>
                  Selected Symptoms:
                </Typography>
                <Box display="flex" flexWrap="wrap" gap={1}>
                  {symptoms.map((symptom) => (
                    <Chip
                      key={symptom}
                      label={symptom}
                      onDelete={() => handleRemoveSymptom(symptom)}
                      color="primary"
                    />
                  ))}
                </Box>
              </Box>
            )}
          </Box>
        );

      case 1:
        return (
          <Box>
            <Typography variant="h6" gutterBottom>
              Additional Information
            </Typography>
            <Typography variant="body2" color="text.secondary" mb={3}>
              This helps us provide more accurate results
            </Typography>

            <Grid container spacing={3}>
              <Grid item xs={12} md={4}>
                <TextField
                  fullWidth
                  label="Age"
                  type="number"
                  value={age}
                  onChange={(e) => setAge(e.target.value)}
                  inputProps={{ min: 0, max: 120 }}
                />
              </Grid>
              <Grid item xs={12} md={4}>
                <FormControl fullWidth>
                  <InputLabel>Gender</InputLabel>
                  <Select
                    value={gender}
                    label="Gender"
                    onChange={(e) => setGender(e.target.value)}
                  >
                    <MenuItem value="male">Male</MenuItem>
                    <MenuItem value="female">Female</MenuItem>
                    <MenuItem value="other">Other</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} md={4}>
                <FormControl fullWidth>
                  <InputLabel>Symptom Duration</InputLabel>
                  <Select
                    value={duration}
                    label="Symptom Duration"
                    onChange={(e) => setDuration(e.target.value)}
                  >
                    <MenuItem value="hours">Less than a day</MenuItem>
                    <MenuItem value="days">1-3 days</MenuItem>
                    <MenuItem value="week">About a week</MenuItem>
                    <MenuItem value="weeks">More than a week</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
            </Grid>
          </Box>
        );

      case 2:
        return results ? (
          <SymptomResult
            conditions={results.conditions || []}
            recommendations={results.recommendations || []}
            urgencyLevel={results.urgencyLevel || 'low'}
          />
        ) : (
          <Box textAlign="center" py={4}>
            <Typography>No results available</Typography>
          </Box>
        );

      default:
        return null;
    }
  };

  return (
    <Box>
      <Typography variant="h4" fontWeight="bold" gutterBottom>
        AI Symptom Checker
      </Typography>
      <Typography variant="body1" color="text.secondary" mb={4}>
        Describe your symptoms and get AI-powered health insights
      </Typography>

      <Alert severity="info" sx={{ mb: 3 }}>
        This tool provides general health information and is not a substitute for professional
        medical advice. Please consult a healthcare provider for diagnosis and treatment.
      </Alert>

      <Stepper activeStep={activeStep} sx={{ mb: 4 }}>
        {steps.map((label) => (
          <Step key={label}>
            <StepLabel>{label}</StepLabel>
          </Step>
        ))}
      </Stepper>

      <Card>
        <CardContent sx={{ p: 4 }}>
          {isLoading ? (
            <LoadingSpinner message="Analyzing your symptoms..." />
          ) : error ? (
            <Box textAlign="center">
              <Alert severity="error" sx={{ mb: 2 }}>
                {error}
              </Alert>
              <Button variant="outlined" onClick={handleReset}>
                Try Again
              </Button>
            </Box>
          ) : (
            <>
              {renderStepContent()}

              <Box display="flex" justifyContent="space-between" mt={4}>
                {activeStep === 2 ? (
                  <Button
                    variant="outlined"
                    startIcon={<RefreshIcon />}
                    onClick={handleReset}
                  >
                    Start Over
                  </Button>
                ) : (
                  <>
                    <Button disabled={activeStep === 0} onClick={handleBack}>
                      Back
                    </Button>
                    {activeStep === 1 ? (
                      <Button
                        variant="contained"
                        endIcon={<SendIcon />}
                        onClick={handleSubmit}
                        disabled={symptoms.length === 0}
                      >
                        Analyze Symptoms
                      </Button>
                    ) : (
                      <Button
                        variant="contained"
                        onClick={handleNext}
                        disabled={symptoms.length === 0}
                      >
                        Next
                      </Button>
                    )}
                  </>
                )}
              </Box>
            </>
          )}
        </CardContent>
      </Card>
    </Box>
  );
};

export default SymptomChecker;
