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
public class PredictionResponse {
    
    private boolean success;
    
    private String predictionType;
    
    private String prediction;
    
    private Double confidence;
    
    private List<PredictionResult> predictions;
    
    private List<String> recommendations;
    
    private String severity;
    
    private List<String> possibleConditions;
    
    private Map<String, Object> analysisDetails;
    
    private String chatResponse;
    
    private List<DrugInteraction> drugInteractions;
    
    private String errorMessage;
    
    private String sessionId;
    
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class PredictionResult {
        private String condition;
        private Double probability;
        private String description;
        private String severity;
    }
    
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class DrugInteraction {
        private String drug1;
        private String drug2;
        private String interactionType;
        private String severity;
        private String description;
        private String recommendation;
    }
}
