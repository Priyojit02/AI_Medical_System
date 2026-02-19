package com.healthcare.repository;

import com.healthcare.model.MedicalRecord;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;

@Repository
public interface MedicalRecordRepository extends JpaRepository<MedicalRecord, Long> {
    
    List<MedicalRecord> findByPatientId(Long patientId);
    
    List<MedicalRecord> findByDoctorId(Long doctorId);
    
    @Query("SELECT mr FROM MedicalRecord mr WHERE mr.patient.id = :patientId ORDER BY mr.createdAt DESC")
    List<MedicalRecord> findByPatientIdOrderByCreatedAtDesc(Long patientId);
    
    @Query("SELECT mr FROM MedicalRecord mr WHERE mr.doctor.id = :doctorId ORDER BY mr.createdAt DESC")
    List<MedicalRecord> findByDoctorIdOrderByCreatedAtDesc(Long doctorId);
    
    @Query("SELECT mr FROM MedicalRecord mr WHERE mr.patient.id = :patientId AND mr.recordType = :recordType")
    List<MedicalRecord> findByPatientIdAndRecordType(Long patientId, MedicalRecord.RecordType recordType);
    
    @Query("SELECT mr FROM MedicalRecord mr WHERE mr.patient.id = :patientId AND mr.createdAt BETWEEN :start AND :end")
    List<MedicalRecord> findByPatientIdAndDateRange(Long patientId, LocalDateTime start, LocalDateTime end);
    
    @Query("SELECT mr FROM MedicalRecord mr WHERE LOWER(mr.diagnosis) LIKE LOWER(CONCAT('%', :keyword, '%'))")
    List<MedicalRecord> searchByDiagnosis(String keyword);
    
    @Query("SELECT mr FROM MedicalRecord mr WHERE mr.appointment.id = :appointmentId")
    MedicalRecord findByAppointmentId(Long appointmentId);
    
    @Query("SELECT COUNT(mr) FROM MedicalRecord mr WHERE mr.patient.id = :patientId")
    long countByPatientId(Long patientId);
}
