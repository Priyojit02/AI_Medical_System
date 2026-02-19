package com.healthcare.service;

import com.healthcare.exception.ResourceNotFoundException;
import com.healthcare.model.Patient;
import com.healthcare.model.User;
import com.healthcare.repository.PatientRepository;
import com.healthcare.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
public class PatientService {

    private final PatientRepository patientRepository;
    private final UserRepository userRepository;

    public List<Patient> getAllPatients() {
        return patientRepository.findAll();
    }

    public Patient getPatientById(Long id) {
        return patientRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Patient", "id", id));
    }

    public Patient getPatientByUserId(Long userId) {
        return patientRepository.findByUserId(userId)
                .orElseThrow(() -> new ResourceNotFoundException("Patient", "userId", userId));
    }

    public Patient getPatientByEmail(String email) {
        return patientRepository.findByEmail(email)
                .orElseThrow(() -> new ResourceNotFoundException("Patient", "email", email));
    }

    public List<Patient> searchPatients(String name) {
        return patientRepository.searchByName(name);
    }

    public List<Patient> getPatientsByDoctor(Long doctorId) {
        return patientRepository.findPatientsByDoctorId(doctorId);
    }

    @Transactional
    public Patient updatePatient(Long id, Patient patientDetails) {
        Patient patient = getPatientById(id);

        if (patientDetails.getDateOfBirth() != null) {
            patient.setDateOfBirth(patientDetails.getDateOfBirth());
        }
        if (patientDetails.getGender() != null) {
            patient.setGender(patientDetails.getGender());
        }
        if (patientDetails.getBloodGroup() != null) {
            patient.setBloodGroup(patientDetails.getBloodGroup());
        }
        if (patientDetails.getAddress() != null) {
            patient.setAddress(patientDetails.getAddress());
        }
        if (patientDetails.getCity() != null) {
            patient.setCity(patientDetails.getCity());
        }
        if (patientDetails.getState() != null) {
            patient.setState(patientDetails.getState());
        }
        if (patientDetails.getZipCode() != null) {
            patient.setZipCode(patientDetails.getZipCode());
        }
        if (patientDetails.getEmergencyContactName() != null) {
            patient.setEmergencyContactName(patientDetails.getEmergencyContactName());
        }
        if (patientDetails.getEmergencyContactPhone() != null) {
            patient.setEmergencyContactPhone(patientDetails.getEmergencyContactPhone());
        }
        if (patientDetails.getAllergies() != null) {
            patient.setAllergies(patientDetails.getAllergies());
        }
        if (patientDetails.getChronicConditions() != null) {
            patient.setChronicConditions(patientDetails.getChronicConditions());
        }
        if (patientDetails.getInsuranceProvider() != null) {
            patient.setInsuranceProvider(patientDetails.getInsuranceProvider());
        }
        if (patientDetails.getInsurancePolicyNumber() != null) {
            patient.setInsurancePolicyNumber(patientDetails.getInsurancePolicyNumber());
        }

        return patientRepository.save(patient);
    }

    @Transactional
    public Patient updatePatientProfile(Long id, User userDetails, Patient patientDetails) {
        Patient patient = getPatientById(id);
        User user = patient.getUser();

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

        return updatePatient(id, patientDetails);
    }

    public long getTotalPatients() {
        return patientRepository.countTotalPatients();
    }
}
