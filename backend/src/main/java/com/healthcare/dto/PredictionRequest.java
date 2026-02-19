package com.healthcare.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;
import java.util.Map;

@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class PredictionRequest {
    
    private String predictionType;
    
    private List<String> symptoms;
    
    private Map<String, Object> patientData;
    
    private String imageBase64;
    
    private String imageType;
    
    private String reportText;
    
    private List<String> medications;
    
    private String chatMessage;
    
    private String sessionId;
    
    private Long patientId;
    
    private Map<String, Object> additionalInfo;
}
