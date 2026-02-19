import React from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  List,
  ListItem,
  ListItemText,
  Divider,
  LinearProgress,
} from '@mui/material';
import {
  Warning as WarningIcon,
  CheckCircle as CheckIcon,
  Info as InfoIcon,
} from '@mui/icons-material';

interface Condition {
  name: string;
  probability: number;
  severity: string;
  description: string;
}

interface SymptomResultProps {
  conditions: Condition[];
  recommendations: string[];
  urgencyLevel: string;
}

const severityColors: Record<string, 'success' | 'warning' | 'error' | 'info'> = {
  mild: 'success',
  moderate: 'warning',
  severe: 'error',
  low: 'success',
  medium: 'warning',
  high: 'error',
};

const SymptomResult: React.FC<SymptomResultProps> = ({
  conditions,
  recommendations,
  urgencyLevel,
}) => {
  const getUrgencyIcon = () => {
    switch (urgencyLevel) {
      case 'high':
        return <WarningIcon color="error" />;
      case 'medium':
        return <WarningIcon color="warning" />;
      default:
        return <CheckIcon color="success" />;
    }
  };

  return (
    <Box>
      {/* Urgency Banner */}
      <Card
        sx={{
          mb: 3,
          bgcolor:
            urgencyLevel === 'high'
              ? 'error.light'
              : urgencyLevel === 'medium'
              ? 'warning.light'
              : 'success.light',
        }}
      >
        <CardContent>
          <Box display="flex" alignItems="center" gap={2}>
            {getUrgencyIcon()}
            <Typography variant="h6">
              Urgency Level: {urgencyLevel.charAt(0).toUpperCase() + urgencyLevel.slice(1)}
            </Typography>
          </Box>
          <Typography variant="body2" sx={{ mt: 1 }}>
            {urgencyLevel === 'high'
              ? 'Please seek medical attention soon.'
              : urgencyLevel === 'medium'
              ? 'Consider scheduling an appointment with your doctor.'
              : 'Symptoms appear manageable with self-care.'}
          </Typography>
        </CardContent>
      </Card>

      {/* Possible Conditions */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Possible Conditions
          </Typography>
          <List>
            {conditions.map((condition, index) => (
              <React.Fragment key={index}>
                <ListItem alignItems="flex-start">
                  <ListItemText
                    primary={
                      <Box display="flex" justifyContent="space-between" alignItems="center">
                        <Typography variant="subtitle1">{condition.name}</Typography>
                        <Chip
                          label={condition.severity}
                          size="small"
                          color={severityColors[condition.severity] || 'default'}
                        />
                      </Box>
                    }
                    secondary={
                      <Box sx={{ mt: 1 }}>
                        <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                          {condition.description}
                        </Typography>
                        <Box display="flex" alignItems="center" gap={1}>
                          <Typography variant="caption">Probability:</Typography>
                          <LinearProgress
                            variant="determinate"
                            value={condition.probability * 100}
                            sx={{ flexGrow: 1, height: 8, borderRadius: 4 }}
                          />
                          <Typography variant="caption">
                            {Math.round(condition.probability * 100)}%
                          </Typography>
                        </Box>
                      </Box>
                    }
                  />
                </ListItem>
                {index < conditions.length - 1 && <Divider />}
              </React.Fragment>
            ))}
          </List>
        </CardContent>
      </Card>

      {/* Recommendations */}
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Recommendations
          </Typography>
          <List dense>
            {recommendations.map((rec, index) => (
              <ListItem key={index}>
                <InfoIcon color="info" sx={{ mr: 1 }} />
                <ListItemText primary={rec} />
              </ListItem>
            ))}
          </List>
        </CardContent>
      </Card>
    </Box>
  );
};

export default SymptomResult;
