package com.healthcare.dto;

import com.healthcare.model.Appointment;
import jakarta.validation.constraints.Future;
import jakarta.validation.constraints.NotNull;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class AppointmentDTO {
    
    private Long id;
    
    @NotNull(message = "Patient ID is required")
    private Long patientId;
    
    private String patientName;
    
    @NotNull(message = "Doctor ID is required")
    private Long doctorId;
    
    private String doctorName;
    
    private String doctorSpecialization;
    
    @NotNull(message = "Appointment date and time is required")
    @Future(message = "Appointment must be in the future")
    private LocalDateTime appointmentDateTime;
    
    private LocalDateTime endDateTime;
    
    private Appointment.AppointmentStatus status;
    
    private Appointment.AppointmentType type;
    
    private String symptoms;
    
    private String notes;
    
    private String doctorNotes;
    
    private String meetingLink;
    
    private String cancellationReason;
    
    private LocalDateTime createdAt;
    
    public static AppointmentDTO fromEntity(Appointment appointment) {
        return AppointmentDTO.builder()
                .id(appointment.getId())
                .patientId(appointment.getPatient().getId())
                .patientName(appointment.getPatient().getUser().getFullName())
                .doctorId(appointment.getDoctor().getId())
                .doctorName(appointment.getDoctor().getUser().getFullName())
                .doctorSpecialization(appointment.getDoctor().getSpecialization())
                .appointmentDateTime(appointment.getAppointmentDateTime())
                .endDateTime(appointment.getEndDateTime())
                .status(appointment.getStatus())
                .type(appointment.getType())
                .symptoms(appointment.getSymptoms())
                .notes(appointment.getNotes())
                .doctorNotes(appointment.getDoctorNotes())
                .meetingLink(appointment.getMeetingLink())
                .cancellationReason(appointment.getCancellationReason())
                .createdAt(appointment.getCreatedAt())
                .build();
    }
}
