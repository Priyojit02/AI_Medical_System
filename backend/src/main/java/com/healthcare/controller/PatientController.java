package com.healthcare.controller;

import com.healthcare.model.MedicalRecord;
import com.healthcare.model.Patient;
import com.healthcare.model.Prescription;
import com.healthcare.service.AppointmentService;
import com.healthcare.service.MedicalRecordService;
import com.healthcare.service.PatientService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/patient")
@RequiredArgsConstructor
public class PatientController {

    private final PatientService patientService;
    private final AppointmentService appointmentService;
    private final MedicalRecordService medicalRecordService;

    @GetMapping
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<List<Patient>> getAllPatients() {
        return ResponseEntity.ok(patientService.getAllPatients());
    }

    @GetMapping("/{id}")
    public ResponseEntity<Patient> getPatientById(@PathVariable Long id) {
        return ResponseEntity.ok(patientService.getPatientById(id));
    }

    @GetMapping("/user/{userId}")
    public ResponseEntity<Patient> getPatientByUserId(@PathVariable Long userId) {
        return ResponseEntity.ok(patientService.getPatientByUserId(userId));
    }

    @GetMapping("/search")
    public ResponseEntity<List<Patient>> searchPatients(@RequestParam String name) {
        return ResponseEntity.ok(patientService.searchPatients(name));
    }

    @PutMapping("/{id}")
    public ResponseEntity<Patient> updatePatient(@PathVariable Long id, @RequestBody Patient patient) {
        return ResponseEntity.ok(patientService.updatePatient(id, patient));
    }

    @GetMapping("/{id}/appointments")
    public ResponseEntity<?> getPatientAppointments(@PathVariable Long id) {
        return ResponseEntity.ok(appointmentService.getAppointmentsByPatient(id));
    }

    @GetMapping("/{id}/medical-records")
    public ResponseEntity<List<MedicalRecord>> getPatientMedicalRecords(@PathVariable Long id) {
        return ResponseEntity.ok(medicalRecordService.getRecordsByPatient(id));
    }

    @GetMapping("/{id}/medical-records/type/{type}")
    public ResponseEntity<List<MedicalRecord>> getPatientMedicalRecordsByType(
            @PathVariable Long id, @PathVariable MedicalRecord.RecordType type) {
        return ResponseEntity.ok(medicalRecordService.getRecordsByPatientAndType(id, type));
    }

    @GetMapping("/{id}/prescriptions")
    public ResponseEntity<List<Prescription>> getPatientPrescriptions(@PathVariable Long id) {
        List<MedicalRecord> records = medicalRecordService.getRecordsByPatient(id);
        List<Prescription> prescriptions = records.stream()
                .flatMap(r -> r.getPrescriptions().stream())
                .filter(Prescription::isActive)
                .toList();
        return ResponseEntity.ok(prescriptions);
    }

    @GetMapping("/stats")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Map<String, Object>> getPatientStats() {
        return ResponseEntity.ok(Map.of(
                "totalPatients", patientService.getTotalPatients()
        ));
    }
}
