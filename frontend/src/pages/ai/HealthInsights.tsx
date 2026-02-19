import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Chip,
  LinearProgress,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Alert,
  Button,
} from '@mui/material';
import {
  TrendingUp as TrendingUpIcon,
  Warning as WarningIcon,
  CheckCircle as CheckIcon,
  Lightbulb as LightbulbIcon,
  Refresh as RefreshIcon,
} from '@mui/icons-material';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';

import aiService from '../../services/aiService';
import LoadingSpinner from '../../components/common/LoadingSpinner';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

const HealthInsights: React.FC = () => {
  const [isLoading, setIsLoading] = useState(true);
  const [insights, setInsights] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  // Mock health data
  const mockInsights = {
    healthScore: 85,
    riskFactors: [
      { factor: 'Blood Pressure', level: 'low', description: 'Your blood pressure is within normal range' },
      { factor: 'BMI', level: 'moderate', description: 'Consider maintaining a healthy weight' },
    ],
    recommendations: [
      'Increase daily water intake to 8 glasses',
      'Aim for 30 minutes of exercise daily',
      'Consider adding more vegetables to your diet',
      'Maintain regular sleep schedule (7-9 hours)',
    ],
    alerts: [],
    trends: {
      labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
      healthScore: [78, 80, 82, 81, 84, 85],
      activity: [60, 65, 70, 72, 75, 78],
    },
  };

  useEffect(() => {
    fetchInsights();
  }, []);

  const fetchInsights = async () => {
    setIsLoading(true);
    setError(null);

    try {
      // In production, this would call the actual API
      // const response = await aiService.getHealthInsights(1);
      // setInsights(response);
      
      // Using mock data for demonstration
      setTimeout(() => {
        setInsights(mockInsights);
        setIsLoading(false);
      }, 1000);
    } catch (err: any) {
      setError('Failed to load health insights');
      setIsLoading(false);
    }
  };

  const chartData = {
    labels: insights?.trends?.labels || [],
    datasets: [
      {
        label: 'Health Score',
        data: insights?.trends?.healthScore || [],
        borderColor: 'rgb(25, 118, 210)',
        backgroundColor: 'rgba(25, 118, 210, 0.5)',
        tension: 0.4,
      },
      {
        label: 'Activity Level',
        data: insights?.trends?.activity || [],
        borderColor: 'rgb(46, 125, 50)',
        backgroundColor: 'rgba(46, 125, 50, 0.5)',
        tension: 0.4,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top' as const,
      },
    },
    scales: {
      y: {
        min: 0,
        max: 100,
      },
    },
  };

  if (isLoading) {
    return <LoadingSpinner message="Loading health insights..." />;
  }

  if (error) {
    return (
      <Box textAlign="center" py={4}>
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
        <Button variant="outlined" startIcon={<RefreshIcon />} onClick={fetchInsights}>
          Retry
        </Button>
      </Box>
    );
  }

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={4}>
        <Box>
          <Typography variant="h4" fontWeight="bold" gutterBottom>
            Health Insights
          </Typography>
          <Typography variant="body1" color="text.secondary">
            AI-powered analysis of your health data
          </Typography>
        </Box>
        <Button variant="outlined" startIcon={<RefreshIcon />} onClick={fetchInsights}>
          Refresh
        </Button>
      </Box>

      <Grid container spacing={3}>
        {/* Health Score */}
        <Grid item xs={12} md={4}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Overall Health Score
              </Typography>
              <Box display="flex" alignItems="center" justifyContent="center" my={3}>
                <Box position="relative" display="inline-flex">
                  <Box
                    sx={{
                      width: 150,
                      height: 150,
                      borderRadius: '50%',
                      bgcolor: insights?.healthScore >= 80 ? 'success.light' : 'warning.light',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    <Typography variant="h2" fontWeight="bold">
                      {insights?.healthScore}
                    </Typography>
                  </Box>
                </Box>
              </Box>
              <Typography variant="body2" color="text.secondary" textAlign="center">
                {insights?.healthScore >= 80
                  ? 'Great job! Your health is in good condition.'
                  : 'There is room for improvement. Check the recommendations below.'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Risk Factors */}
        <Grid item xs={12} md={8}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Risk Factors
              </Typography>
              {insights?.riskFactors?.length > 0 ? (
                <List>
                  {insights.riskFactors.map((risk: any, index: number) => (
                    <ListItem key={index}>
                      <ListItemIcon>
                        {risk.level === 'low' ? (
                          <CheckIcon color="success" />
                        ) : risk.level === 'high' ? (
                          <WarningIcon color="error" />
                        ) : (
                          <WarningIcon color="warning" />
                        )}
                      </ListItemIcon>
                      <ListItemText
                        primary={
                          <Box display="flex" alignItems="center" gap={1}>
                            {risk.factor}
                            <Chip
                              label={risk.level}
                              size="small"
                              color={
                                risk.level === 'low'
                                  ? 'success'
                                  : risk.level === 'high'
                                  ? 'error'
                                  : 'warning'
                              }
                            />
                          </Box>
                        }
                        secondary={risk.description}
                      />
                    </ListItem>
                  ))}
                </List>
              ) : (
                <Typography color="text.secondary">No significant risk factors identified</Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Trends Chart */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Health Trends
              </Typography>
              <Box sx={{ height: 300 }}>
                <Line data={chartData} options={chartOptions} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Recommendations */}
        <Grid item xs={12} md={4}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Recommendations
              </Typography>
              <List dense>
                {insights?.recommendations?.map((rec: string, index: number) => (
                  <ListItem key={index}>
                    <ListItemIcon>
                      <LightbulbIcon color="primary" />
                    </ListItemIcon>
                    <ListItemText primary={rec} />
                  </ListItem>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* Alerts */}
        {insights?.alerts?.length > 0 && (
          <Grid item xs={12}>
            <Alert severity="warning">
              <Typography variant="subtitle2">Health Alerts</Typography>
              <ul>
                {insights.alerts.map((alert: string, index: number) => (
                  <li key={index}>{alert}</li>
                ))}
              </ul>
            </Alert>
          </Grid>
        )}
      </Grid>
    </Box>
  );
};

export default HealthInsights;
