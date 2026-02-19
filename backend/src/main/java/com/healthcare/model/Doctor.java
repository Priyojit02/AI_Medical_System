package com.healthcare.model;

import jakarta.persistence.*;
import lombok.*;

import java.math.BigDecimal;
import java.time.LocalTime;
import java.util.ArrayList;
import java.util.List;

@Entity
@Table(name = "doctors")
@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class Doctor {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @OneToOne(cascade = CascadeType.ALL)
    @JoinColumn(name = "user_id", referencedColumnName = "id")
    private User user;

    @Column(nullable = false)
    private String specialization;

    private String qualification;

    private String licenseNumber;

    private Integer experienceYears;

    @Column(columnDefinition = "TEXT")
    private String bio;

    private BigDecimal consultationFee;

    private LocalTime workStartTime;

    private LocalTime workEndTime;

    @ElementCollection
    @CollectionTable(name = "doctor_working_days", joinColumns = @JoinColumn(name = "doctor_id"))
    @Column(name = "day")
    private List<String> workingDays = new ArrayList<>();

    private Integer slotDurationMinutes = 30;

    private boolean availableForOnlineConsultation = true;

    private Double rating = 0.0;

    private Integer totalReviews = 0;

    @OneToMany(mappedBy = "doctor", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<Appointment> appointments = new ArrayList<>();

    private String hospitalAffiliation;

    private String department;
}
