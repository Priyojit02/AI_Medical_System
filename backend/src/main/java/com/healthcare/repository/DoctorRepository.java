package com.healthcare.repository;

import com.healthcare.model.Doctor;
import com.healthcare.model.User;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface DoctorRepository extends JpaRepository<Doctor, Long> {
    
    Optional<Doctor> findByUser(User user);
    
    Optional<Doctor> findByUserId(Long userId);
    
    @Query("SELECT d FROM Doctor d WHERE d.user.email = :email")
    Optional<Doctor> findByEmail(String email);
    
    List<Doctor> findBySpecialization(String specialization);
    
    @Query("SELECT d FROM Doctor d WHERE d.availableForOnlineConsultation = true")
    List<Doctor> findAvailableForOnlineConsultation();
    
    @Query("SELECT d FROM Doctor d WHERE LOWER(d.user.firstName) LIKE LOWER(CONCAT('%', :name, '%')) OR LOWER(d.user.lastName) LIKE LOWER(CONCAT('%', :name, '%'))")
    List<Doctor> searchByName(String name);
    
    @Query("SELECT d FROM Doctor d WHERE LOWER(d.specialization) LIKE LOWER(CONCAT('%', :keyword, '%')) OR LOWER(d.user.firstName) LIKE LOWER(CONCAT('%', :keyword, '%')) OR LOWER(d.user.lastName) LIKE LOWER(CONCAT('%', :keyword, '%'))")
    List<Doctor> searchByKeyword(String keyword);
    
    @Query("SELECT d FROM Doctor d ORDER BY d.rating DESC")
    List<Doctor> findTopRatedDoctors();
    
    @Query("SELECT DISTINCT d.specialization FROM Doctor d")
    List<String> findAllSpecializations();
    
    @Query("SELECT COUNT(d) FROM Doctor d")
    long countTotalDoctors();
}
