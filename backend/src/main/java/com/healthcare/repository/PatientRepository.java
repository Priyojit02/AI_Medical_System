package com.healthcare.repository;

import com.healthcare.model.Patient;
import com.healthcare.model.User;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface PatientRepository extends JpaRepository<Patient, Long> {
    
    Optional<Patient> findByUser(User user);
    
    Optional<Patient> findByUserId(Long userId);
    
    @Query("SELECT p FROM Patient p WHERE p.user.email = :email")
    Optional<Patient> findByEmail(String email);
    
    @Query("SELECT p FROM Patient p WHERE LOWER(p.user.firstName) LIKE LOWER(CONCAT('%', :name, '%')) OR LOWER(p.user.lastName) LIKE LOWER(CONCAT('%', :name, '%'))")
    List<Patient> searchByName(String name);
    
    @Query("SELECT p FROM Patient p WHERE p.bloodGroup = :bloodGroup")
    List<Patient> findByBloodGroup(String bloodGroup);
    
    @Query("SELECT p FROM Patient p JOIN p.appointments a WHERE a.doctor.id = :doctorId")
    List<Patient> findPatientsByDoctorId(Long doctorId);
    
    @Query("SELECT COUNT(p) FROM Patient p")
    long countTotalPatients();
}
