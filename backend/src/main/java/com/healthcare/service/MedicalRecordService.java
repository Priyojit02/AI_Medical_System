package com.healthcare.service;

import com.healthcare.exception.ResourceNotFoundException;
import com.healthcare.model.*;
import com.healthcare.repository.AppointmentRepository;
import com.healthcare.repository.DoctorRepository;
import com.healthcare.repository.MedicalRecordRepository;
import com.healthcare.repository.PatientRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
public class MedicalRecordService {

    private final MedicalRecordRepository medicalRecordRepository;
    private final PatientRepository patientRepository;
    private final DoctorRepository doctorRepository;
    private final AppointmentRepository appointmentRepository;
    private final AIIntegrationService aiIntegrationService;

    public List<MedicalRecord> getAllRecords() {
        return medicalRecordRepository.findAll();
    }

    public MedicalRecord getRecordById(Long id) {
        return medicalRecordRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("MedicalRecord", "id", id));
    }

    public List<MedicalRecord> getRecordsByPatient(Long patientId) {
        return medicalRecordRepository.findByPatientIdOrderByCreatedAtDesc(patientId);
    }

    public List<MedicalRecord> getRecordsByDoctor(Long doctorId) {
        return medicalRecordRepository.findByDoctorIdOrderByCreatedAtDesc(doctorId);
    }

    public List<MedicalRecord> getRecordsByPatientAndType(Long patientId, MedicalRecord.RecordType recordType) {
        return medicalRecordRepository.findByPatientIdAndRecordType(patientId, recordType);
    }

    @Transactional
    public MedicalRecord createRecord(MedicalRecord record, Long patientId, Long doctorId, Long appointmentId) {
        Patient patient = patientRepository.findById(patientId)
                .orElseThrow(() -> new ResourceNotFoundException("Patient", "id", patientId));

        Doctor doctor = doctorRepository.findById(doctorId)
                .orElseThrow(() -> new ResourceNotFoundException("Doctor", "id", doctorId));

        record.setPatient(patient);
        record.setDoctor(doctor);

        if (appointmentId != null) {
            Appointment appointment = appointmentRepository.findById(appointmentId)
                    .orElseThrow(() -> new ResourceNotFoundException("Appointment", "id", appointmentId));
            record.setAppointment(appointment);
        }

        // Get AI analysis for the diagnosis
        try {
            String aiAnalysis = aiIntegrationService.analyzeReport(record.getDiagnosis(), record.getSymptoms());
            record.setAiAnalysis(aiAnalysis);
        } catch (Exception e) {
            log.warn("Failed to get AI analysis: {}", e.getMessage());
        }

        return medicalRecordRepository.save(record);
    }

    @Transactional
    public MedicalRecord updateRecord(Long id, MedicalRecord recordDetails) {
        MedicalRecord record = getRecordById(id);

        if (recordDetails.getDiagnosis() != null) {
            record.setDiagnosis(recordDetails.getDiagnosis());
        }
        if (recordDetails.getSymptoms() != null) {
            record.setSymptoms(recordDetails.getSymptoms());
        }
        if (recordDetails.getPhysicalExamination() != null) {
            record.setPhysicalExamination(recordDetails.getPhysicalExamination());
        }
        if (recordDetails.getTreatmentPlan() != null) {
            record.setTreatmentPlan(recordDetails.getTreatmentPlan());
        }
        if (recordDetails.getLabResults() != null) {
            record.setLabResults(recordDetails.getLabResults());
        }
        if (recordDetails.getVitalsSummary() != null) {
            record.setVitalsSummary(recordDetails.getVitalsSummary());
        }
        if (recordDetails.getTemperature() != null) {
            record.setTemperature(recordDetails.getTemperature());
        }
        if (recordDetails.getHeartRate() != null) {
            record.setHeartRate(recordDetails.getHeartRate());
        }
        if (recordDetails.getBloodPressure() != null) {
            record.setBloodPressure(recordDetails.getBloodPressure());
        }
        if (recordDetails.getRespiratoryRate() != null) {
            record.setRespiratoryRate(recordDetails.getRespiratoryRate());
        }
        if (recordDetails.getWeight() != null) {
            record.setWeight(recordDetails.getWeight());
        }
        if (recordDetails.getHeight() != null) {
            record.setHeight(recordDetails.getHeight());
        }

        return medicalRecordRepository.save(record);
    }

    @Transactional
    public Prescription addPrescription(Long recordId, Prescription prescription) {
        MedicalRecord record = getRecordById(recordId);
        prescription.setMedicalRecord(record);

        // Check for drug interactions using AI
        try {
            List<String> currentMedications = record.getPrescriptions().stream()
                    .filter(Prescription::isActive)
                    .map(Prescription::getMedicationName)
                    .toList();

            if (!currentMedications.isEmpty()) {
                String interactionWarning = aiIntegrationService.checkDrugInteractions(
                        prescription.getMedicationName(), currentMedications);
                prescription.setAiDrugInteractionWarning(interactionWarning);
            }
        } catch (Exception e) {
            log.warn("Failed to check drug interactions: {}", e.getMessage());
        }

        record.getPrescriptions().add(prescription);
        medicalRecordRepository.save(record);

        return prescription;
    }

    @Transactional
    public void addAttachment(Long recordId, String attachmentUrl) {
        MedicalRecord record = getRecordById(recordId);
        record.getAttachments().add(attachmentUrl);
        medicalRecordRepository.save(record);
    }

    public long countRecordsByPatient(Long patientId) {
        return medicalRecordRepository.countByPatientId(patientId);
    }

    public List<MedicalRecord> searchByDiagnosis(String keyword) {
        return medicalRecordRepository.searchByDiagnosis(keyword);
    }
}
