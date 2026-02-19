package com.healthcare.model;

import jakarta.persistence.*;
import lombok.*;
import org.hibernate.annotations.CreationTimestamp;

import java.time.LocalDateTime;

@Entity
@Table(name = "notifications")
@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class Notification {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "user_id", nullable = false)
    private User user;

    @Column(nullable = false)
    private String title;

    @Column(columnDefinition = "TEXT", nullable = false)
    private String message;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private NotificationType type;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private NotificationChannel channel = NotificationChannel.IN_APP;

    private boolean read = false;

    private LocalDateTime readAt;

    private String actionUrl;

    private String referenceId;

    @Enumerated(EnumType.STRING)
    private ReferenceType referenceType;

    @CreationTimestamp
    private LocalDateTime createdAt;

    private LocalDateTime sentAt;

    private boolean sent = false;

    public enum NotificationType {
        APPOINTMENT_REMINDER,
        APPOINTMENT_CONFIRMED,
        APPOINTMENT_CANCELLED,
        PRESCRIPTION_READY,
        LAB_RESULTS_READY,
        BILL_GENERATED,
        PAYMENT_RECEIVED,
        GENERAL,
        AI_HEALTH_ALERT,
        SYSTEM
    }

    public enum NotificationChannel {
        IN_APP,
        EMAIL,
        SMS,
        PUSH
    }

    public enum ReferenceType {
        APPOINTMENT,
        MEDICAL_RECORD,
        PRESCRIPTION,
        BILL,
        USER
    }
}
