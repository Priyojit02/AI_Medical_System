package com.healthcare.service;

import com.healthcare.exception.ResourceNotFoundException;
import com.healthcare.model.Doctor;
import com.healthcare.model.User;
import com.healthcare.repository.DoctorRepository;
import com.healthcare.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
public class DoctorService {

    private final DoctorRepository doctorRepository;
    private final UserRepository userRepository;

    public List<Doctor> getAllDoctors() {
        return doctorRepository.findAll();
    }

    public Doctor getDoctorById(Long id) {
        return doctorRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Doctor", "id", id));
    }

    public Doctor getDoctorByUserId(Long userId) {
        return doctorRepository.findByUserId(userId)
                .orElseThrow(() -> new ResourceNotFoundException("Doctor", "userId", userId));
    }

    public Doctor getDoctorByEmail(String email) {
        return doctorRepository.findByEmail(email)
                .orElseThrow(() -> new ResourceNotFoundException("Doctor", "email", email));
    }

    public List<Doctor> getDoctorsBySpecialization(String specialization) {
        return doctorRepository.findBySpecialization(specialization);
    }

    public List<Doctor> searchDoctors(String keyword) {
        return doctorRepository.searchByKeyword(keyword);
    }

    public List<Doctor> getAvailableForOnlineConsultation() {
        return doctorRepository.findAvailableForOnlineConsultation();
    }

    public List<Doctor> getTopRatedDoctors() {
        return doctorRepository.findTopRatedDoctors();
    }

    public List<String> getAllSpecializations() {
        return doctorRepository.findAllSpecializations();
    }

    @Transactional
    public Doctor updateDoctor(Long id, Doctor doctorDetails) {
        Doctor doctor = getDoctorById(id);

        if (doctorDetails.getSpecialization() != null) {
            doctor.setSpecialization(doctorDetails.getSpecialization());
        }
        if (doctorDetails.getQualification() != null) {
            doctor.setQualification(doctorDetails.getQualification());
        }
        if (doctorDetails.getLicenseNumber() != null) {
            doctor.setLicenseNumber(doctorDetails.getLicenseNumber());
        }
        if (doctorDetails.getExperienceYears() != null) {
            doctor.setExperienceYears(doctorDetails.getExperienceYears());
        }
        if (doctorDetails.getBio() != null) {
            doctor.setBio(doctorDetails.getBio());
        }
        if (doctorDetails.getConsultationFee() != null) {
            doctor.setConsultationFee(doctorDetails.getConsultationFee());
        }
        if (doctorDetails.getWorkStartTime() != null) {
            doctor.setWorkStartTime(doctorDetails.getWorkStartTime());
        }
        if (doctorDetails.getWorkEndTime() != null) {
            doctor.setWorkEndTime(doctorDetails.getWorkEndTime());
        }
        if (doctorDetails.getWorkingDays() != null) {
            doctor.setWorkingDays(doctorDetails.getWorkingDays());
        }
        if (doctorDetails.getSlotDurationMinutes() != null) {
            doctor.setSlotDurationMinutes(doctorDetails.getSlotDurationMinutes());
        }
        if (doctorDetails.getHospitalAffiliation() != null) {
            doctor.setHospitalAffiliation(doctorDetails.getHospitalAffiliation());
        }
        if (doctorDetails.getDepartment() != null) {
            doctor.setDepartment(doctorDetails.getDepartment());
        }

        doctor.setAvailableForOnlineConsultation(doctorDetails.isAvailableForOnlineConsultation());

        return doctorRepository.save(doctor);
    }

    @Transactional
    public Doctor updateDoctorProfile(Long id, User userDetails, Doctor doctorDetails) {
        Doctor doctor = getDoctorById(id);
        User user = doctor.getUser();

        if (userDetails.getFirstName() != null) {
            user.setFirstName(userDetails.getFirstName());
        }
        if (userDetails.getLastName() != null) {
            user.setLastName(userDetails.getLastName());
        }
        if (userDetails.getPhone() != null) {
            user.setPhone(userDetails.getPhone());
        }
        if (userDetails.getProfileImage() != null) {
            user.setProfileImage(userDetails.getProfileImage());
        }

        userRepository.save(user);

        return updateDoctor(id, doctorDetails);
    }

    @Transactional
    public void updateDoctorRating(Long doctorId, Double newRating) {
        Doctor doctor = getDoctorById(doctorId);
        double currentRating = doctor.getRating();
        int totalReviews = doctor.getTotalReviews();

        double updatedRating = ((currentRating * totalReviews) + newRating) / (totalReviews + 1);
        doctor.setRating(Math.round(updatedRating * 10.0) / 10.0);
        doctor.setTotalReviews(totalReviews + 1);

        doctorRepository.save(doctor);
    }

    public long getTotalDoctors() {
        return doctorRepository.countTotalDoctors();
    }
}
