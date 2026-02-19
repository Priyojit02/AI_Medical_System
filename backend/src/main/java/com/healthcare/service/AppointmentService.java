package com.healthcare.service;

import com.healthcare.dto.AppointmentDTO;
import com.healthcare.exception.ResourceNotFoundException;
import com.healthcare.model.Appointment;
import com.healthcare.model.Doctor;
import com.healthcare.model.Patient;
import com.healthcare.repository.AppointmentRepository;
import com.healthcare.repository.DoctorRepository;
import com.healthcare.repository.PatientRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.time.LocalTime;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
@Slf4j
public class AppointmentService {

    private final AppointmentRepository appointmentRepository;
    private final PatientRepository patientRepository;
    private final DoctorRepository doctorRepository;
    private final NotificationService notificationService;

    public List<AppointmentDTO> getAllAppointments() {
        return appointmentRepository.findAll().stream()
                .map(AppointmentDTO::fromEntity)
                .collect(Collectors.toList());
    }

    public AppointmentDTO getAppointmentById(Long id) {
        Appointment appointment = appointmentRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Appointment", "id", id));
        return AppointmentDTO.fromEntity(appointment);
    }

    public List<AppointmentDTO> getAppointmentsByPatient(Long patientId) {
        return appointmentRepository.findByPatientIdOrderByDateTime(patientId).stream()
                .map(AppointmentDTO::fromEntity)
                .collect(Collectors.toList());
    }

    public List<AppointmentDTO> getAppointmentsByDoctor(Long doctorId) {
        return appointmentRepository.findByDoctorIdOrderByDateTime(doctorId).stream()
                .map(AppointmentDTO::fromEntity)
                .collect(Collectors.toList());
    }

    public List<AppointmentDTO> getUpcomingAppointments(Long doctorId) {
        LocalDateTime now = LocalDateTime.now();
        LocalDateTime endOfWeek = now.plusDays(7);
        return appointmentRepository.findByDoctorIdAndDateRange(doctorId, now, endOfWeek).stream()
                .map(AppointmentDTO::fromEntity)
                .collect(Collectors.toList());
    }

    @Transactional
    public AppointmentDTO createAppointment(AppointmentDTO dto) {
        Patient patient = patientRepository.findById(dto.getPatientId())
                .orElseThrow(() -> new ResourceNotFoundException("Patient", "id", dto.getPatientId()));

        Doctor doctor = doctorRepository.findById(dto.getDoctorId())
                .orElseThrow(() -> new ResourceNotFoundException("Doctor", "id", dto.getDoctorId()));

        // Check for conflicting appointments
        List<Appointment> existingAppointments = appointmentRepository.findByDoctorIdAndDateRange(
                dto.getDoctorId(),
                dto.getAppointmentDateTime().minusMinutes(doctor.getSlotDurationMinutes()),
                dto.getAppointmentDateTime().plusMinutes(doctor.getSlotDurationMinutes())
        );

        if (!existingAppointments.isEmpty()) {
            throw new IllegalArgumentException("Time slot not available");
        }

        Appointment appointment = Appointment.builder()
                .patient(patient)
                .doctor(doctor)
                .appointmentDateTime(dto.getAppointmentDateTime())
                .endDateTime(dto.getAppointmentDateTime().plusMinutes(doctor.getSlotDurationMinutes()))
                .status(Appointment.AppointmentStatus.SCHEDULED)
                .type(dto.getType() != null ? dto.getType() : Appointment.AppointmentType.IN_PERSON)
                .symptoms(dto.getSymptoms())
                .notes(dto.getNotes())
                .build();

        if (appointment.getType() == Appointment.AppointmentType.VIDEO_CALL) {
            appointment.setMeetingLink("https://meet.healthcare.com/" + UUID.randomUUID().toString());
        }

        appointment = appointmentRepository.save(appointment);

        // Send notification
        notificationService.sendAppointmentConfirmation(appointment);

        return AppointmentDTO.fromEntity(appointment);
    }

    @Transactional
    public AppointmentDTO updateAppointment(Long id, AppointmentDTO dto) {
        Appointment appointment = appointmentRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Appointment", "id", id));

        if (dto.getAppointmentDateTime() != null) {
            appointment.setAppointmentDateTime(dto.getAppointmentDateTime());
            appointment.setEndDateTime(dto.getAppointmentDateTime()
                    .plusMinutes(appointment.getDoctor().getSlotDurationMinutes()));
        }
        if (dto.getStatus() != null) {
            appointment.setStatus(dto.getStatus());
        }
        if (dto.getType() != null) {
            appointment.setType(dto.getType());
        }
        if (dto.getSymptoms() != null) {
            appointment.setSymptoms(dto.getSymptoms());
        }
        if (dto.getNotes() != null) {
            appointment.setNotes(dto.getNotes());
        }
        if (dto.getDoctorNotes() != null) {
            appointment.setDoctorNotes(dto.getDoctorNotes());
        }

        appointment = appointmentRepository.save(appointment);
        return AppointmentDTO.fromEntity(appointment);
    }

    @Transactional
    public AppointmentDTO cancelAppointment(Long id, String reason) {
        Appointment appointment = appointmentRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Appointment", "id", id));

        appointment.setStatus(Appointment.AppointmentStatus.CANCELLED);
        appointment.setCancellationReason(reason);

        appointment = appointmentRepository.save(appointment);

        // Send cancellation notification
        notificationService.sendAppointmentCancellation(appointment);

        return AppointmentDTO.fromEntity(appointment);
    }

    @Transactional
    public AppointmentDTO completeAppointment(Long id, String doctorNotes) {
        Appointment appointment = appointmentRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Appointment", "id", id));

        appointment.setStatus(Appointment.AppointmentStatus.COMPLETED);
        appointment.setDoctorNotes(doctorNotes);

        appointment = appointmentRepository.save(appointment);
        return AppointmentDTO.fromEntity(appointment);
    }

    public List<LocalTime> getAvailableSlots(Long doctorId, LocalDateTime date) {
        Doctor doctor = doctorRepository.findById(doctorId)
                .orElseThrow(() -> new ResourceNotFoundException("Doctor", "id", doctorId));

        List<Appointment> existingAppointments = appointmentRepository.findByDoctorIdAndDate(doctorId, date);

        List<LocalTime> allSlots = generateTimeSlots(
                doctor.getWorkStartTime(),
                doctor.getWorkEndTime(),
                doctor.getSlotDurationMinutes()
        );

        List<LocalTime> bookedSlots = existingAppointments.stream()
                .filter(a -> a.getStatus() != Appointment.AppointmentStatus.CANCELLED)
                .map(a -> a.getAppointmentDateTime().toLocalTime())
                .collect(Collectors.toList());

        return allSlots.stream()
                .filter(slot -> !bookedSlots.contains(slot))
                .collect(Collectors.toList());
    }

    private List<LocalTime> generateTimeSlots(LocalTime start, LocalTime end, int slotDuration) {
        List<LocalTime> slots = new ArrayList<>();
        LocalTime current = start;
        while (current.plusMinutes(slotDuration).isBefore(end) || current.plusMinutes(slotDuration).equals(end)) {
            slots.add(current);
            current = current.plusMinutes(slotDuration);
        }
        return slots;
    }

    public long countAppointmentsByStatus(Appointment.AppointmentStatus status) {
        return appointmentRepository.countByStatus(status);
    }

    public long countTodayAppointments() {
        LocalDateTime startOfDay = LocalDateTime.now().withHour(0).withMinute(0).withSecond(0);
        LocalDateTime endOfDay = startOfDay.plusDays(1);
        return appointmentRepository.countAppointmentsInRange(startOfDay, endOfDay);
    }
}
