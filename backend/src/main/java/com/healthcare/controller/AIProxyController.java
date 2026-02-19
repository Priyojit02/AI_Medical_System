package com.healthcare.controller;

import com.healthcare.dto.PredictionRequest;
import com.healthcare.dto.PredictionResponse;
import com.healthcare.service.AIIntegrationService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/ai")
@RequiredArgsConstructor
public class AIProxyController {

    private final AIIntegrationService aiIntegrationService;

    @PostMapping("/symptoms/analyze")
    public ResponseEntity<PredictionResponse> analyzeSymptoms(@RequestBody PredictionRequest request) {
        PredictionResponse response = aiIntegrationService.analyzeSymptoms(
                request.getSymptoms(),
                request.getPatientData()
        );
        return ResponseEntity.ok(response);
    }

    @PostMapping("/disease/predict")
    public ResponseEntity<PredictionResponse> predictDisease(@RequestBody PredictionRequest request) {
        PredictionResponse response = aiIntegrationService.predictDisease(
                request.getSymptoms(),
                request.getPatientData()
        );
        return ResponseEntity.ok(response);
    }

    @PostMapping("/xray/analyze")
    public ResponseEntity<PredictionResponse> analyzeXRay(@RequestBody PredictionRequest request) {
        PredictionResponse response = aiIntegrationService.analyzeXRay(
                request.getImageBase64(),
                request.getImageType()
        );
        return ResponseEntity.ok(response);
    }

    @PostMapping("/drug/interactions")
    public ResponseEntity<String> checkDrugInteractions(@RequestBody PredictionRequest request) {
        String newMedication = (String) request.getAdditionalInfo().get("newMedication");
        String result = aiIntegrationService.checkDrugInteractions(
                newMedication,
                request.getMedications()
        );
        return ResponseEntity.ok(result != null ? result : "No interactions found");
    }

    @PostMapping("/chat")
    public ResponseEntity<PredictionResponse> chat(@RequestBody PredictionRequest request) {
        PredictionResponse response = aiIntegrationService.chat(
                request.getChatMessage(),
                request.getSessionId(),
                request.getPatientId()
        );
        return ResponseEntity.ok(response);
    }

    @PostMapping("/health-insights")
    public ResponseEntity<PredictionResponse> getHealthInsights(@RequestBody PredictionRequest request) {
        PredictionResponse response = aiIntegrationService.getHealthInsights(
                request.getPatientId(),
                request.getPatientData()
        );
        return ResponseEntity.ok(response);
    }
}
