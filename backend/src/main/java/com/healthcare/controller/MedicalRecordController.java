package com.healthcare.controller;

import com.healthcare.model.MedicalRecord;
import com.healthcare.model.Prescription;
import com.healthcare.service.MedicalRecordService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/medical-records")
@RequiredArgsConstructor
public class MedicalRecordController {

    private final MedicalRecordService medicalRecordService;

    @GetMapping
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<List<MedicalRecord>> getAllRecords() {
        return ResponseEntity.ok(medicalRecordService.getAllRecords());
    }

    @GetMapping("/{id}")
    public ResponseEntity<MedicalRecord> getRecordById(@PathVariable Long id) {
        return ResponseEntity.ok(medicalRecordService.getRecordById(id));
    }

    @PostMapping
    @PreAuthorize("hasAnyRole('DOCTOR', 'ADMIN')")
    public ResponseEntity<MedicalRecord> createRecord(
            @RequestBody MedicalRecord record,
            @RequestParam Long patientId,
            @RequestParam Long doctorId,
            @RequestParam(required = false) Long appointmentId) {
        return ResponseEntity.ok(medicalRecordService.createRecord(record, patientId, doctorId, appointmentId));
    }

    @PutMapping("/{id}")
    @PreAuthorize("hasAnyRole('DOCTOR', 'ADMIN')")
    public ResponseEntity<MedicalRecord> updateRecord(@PathVariable Long id, @RequestBody MedicalRecord record) {
        return ResponseEntity.ok(medicalRecordService.updateRecord(id, record));
    }

    @PostMapping("/{id}/prescriptions")
    @PreAuthorize("hasAnyRole('DOCTOR', 'ADMIN')")
    public ResponseEntity<Prescription> addPrescription(@PathVariable Long id, @RequestBody Prescription prescription) {
        return ResponseEntity.ok(medicalRecordService.addPrescription(id, prescription));
    }

    @PostMapping("/{id}/attachments")
    @PreAuthorize("hasAnyRole('DOCTOR', 'ADMIN')")
    public ResponseEntity<Map<String, String>> addAttachment(
            @PathVariable Long id, @RequestBody Map<String, String> body) {
        String attachmentUrl = body.get("attachmentUrl");
        medicalRecordService.addAttachment(id, attachmentUrl);
        return ResponseEntity.ok(Map.of("message", "Attachment added successfully"));
    }

    @GetMapping("/search")
    @PreAuthorize("hasAnyRole('DOCTOR', 'ADMIN')")
    public ResponseEntity<List<MedicalRecord>> searchByDiagnosis(@RequestParam String keyword) {
        return ResponseEntity.ok(medicalRecordService.searchByDiagnosis(keyword));
    }
}
