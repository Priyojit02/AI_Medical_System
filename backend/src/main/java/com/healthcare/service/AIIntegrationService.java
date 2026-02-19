package com.healthcare.service;

import com.healthcare.dto.PredictionRequest;
import com.healthcare.dto.PredictionResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.time.Duration;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
@Slf4j
public class AIIntegrationService {

    private final WebClient.Builder webClientBuilder;

    @Value("${ai-service.url}")
    private String aiServiceUrl;

    private WebClient getWebClient() {
        return webClientBuilder.baseUrl(aiServiceUrl).build();
    }

    public PredictionResponse analyzeSymptoms(List<String> symptoms, Map<String, Object> patientData) {
        PredictionRequest request = PredictionRequest.builder()
                .predictionType("symptom_analysis")
                .symptoms(symptoms)
                .patientData(patientData)
                .build();

        return callAIService("/api/v1/symptom/analyze", request);
    }

    public PredictionResponse predictDisease(List<String> symptoms, Map<String, Object> patientData) {
        PredictionRequest request = PredictionRequest.builder()
                .predictionType("disease_prediction")
                .symptoms(symptoms)
                .patientData(patientData)
                .build();

        return callAIService("/api/v1/prediction/disease", request);
    }

    public PredictionResponse analyzeXRay(String imageBase64, String imageType) {
        PredictionRequest request = PredictionRequest.builder()
                .predictionType("xray_analysis")
                .imageBase64(imageBase64)
                .imageType(imageType)
                .build();

        return callAIService("/api/v1/image/analyze", request);
    }

    public String analyzeReport(String diagnosis, String symptoms) {
        PredictionRequest request = PredictionRequest.builder()
                .predictionType("report_analysis")
                .reportText(diagnosis + "\n" + symptoms)
                .build();

        PredictionResponse response = callAIService("/api/v1/report/analyze", request);
        return response.getPrediction();
    }

    public String checkDrugInteractions(String newMedication, List<String> currentMedications) {
        PredictionRequest request = PredictionRequest.builder()
                .predictionType("drug_interaction")
                .medications(currentMedications)
                .additionalInfo(Map.of("newMedication", newMedication))
                .build();

        PredictionResponse response = callAIService("/api/v1/drug/interactions", request);
        
        if (response.getDrugInteractions() != null && !response.getDrugInteractions().isEmpty()) {
            StringBuilder warnings = new StringBuilder();
            for (PredictionResponse.DrugInteraction interaction : response.getDrugInteractions()) {
                warnings.append(String.format("%s + %s: %s (%s)\n",
                        interaction.getDrug1(),
                        interaction.getDrug2(),
                        interaction.getDescription(),
                        interaction.getSeverity()));
            }
            return warnings.toString();
        }
        return null;
    }

    public PredictionResponse chat(String message, String sessionId, Long patientId) {
        PredictionRequest request = PredictionRequest.builder()
                .predictionType("chat")
                .chatMessage(message)
                .sessionId(sessionId)
                .patientId(patientId)
                .build();

        return callAIService("/api/v1/chatbot/message", request);
    }

    public PredictionResponse getHealthInsights(Long patientId, Map<String, Object> healthData) {
        PredictionRequest request = PredictionRequest.builder()
                .predictionType("health_insights")
                .patientId(patientId)
                .patientData(healthData)
                .build();

        return callAIService("/api/v1/prediction/insights", request);
    }

    private PredictionResponse callAIService(String endpoint, PredictionRequest request) {
        try {
            return getWebClient()
                    .post()
                    .uri(endpoint)
                    .bodyValue(request)
                    .retrieve()
                    .bodyToMono(PredictionResponse.class)
                    .timeout(Duration.ofSeconds(30))
                    .onErrorResume(e -> {
                        log.error("AI Service error: {}", e.getMessage());
                        return Mono.just(PredictionResponse.builder()
                                .success(false)
                                .errorMessage("AI service temporarily unavailable")
                                .build());
                    })
                    .block();
        } catch (Exception e) {
            log.error("Failed to call AI service: {}", e.getMessage());
            return PredictionResponse.builder()
                    .success(false)
                    .errorMessage("Failed to connect to AI service")
                    .build();
        }
    }
}
