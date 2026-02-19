package com.healthcare.service;

import com.healthcare.config.RabbitMQConfig;
import com.healthcare.model.Appointment;
import com.healthcare.model.Bill;
import com.healthcare.model.Notification;
import com.healthcare.model.User;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.util.*;

@Service
@RequiredArgsConstructor
@Slf4j
public class NotificationService {

    private final RabbitTemplate rabbitTemplate;
    private final EmailService emailService;

    // In-memory storage for demo
    private final Map<Long, Notification> notifications = new HashMap<>();
    private Long notificationIdCounter = 1L;

    public List<Notification> getNotificationsByUser(Long userId) {
        return notifications.values().stream()
                .filter(n -> n.getUser().getId().equals(userId))
                .sorted(Comparator.comparing(Notification::getCreatedAt).reversed())
                .toList();
    }

    public List<Notification> getUnreadNotifications(Long userId) {
        return notifications.values().stream()
                .filter(n -> n.getUser().getId().equals(userId) && !n.isRead())
                .sorted(Comparator.comparing(Notification::getCreatedAt).reversed())
                .toList();
    }

    public long countUnreadNotifications(Long userId) {
        return notifications.values().stream()
                .filter(n -> n.getUser().getId().equals(userId) && !n.isRead())
                .count();
    }

    public void markAsRead(Long notificationId) {
        Notification notification = notifications.get(notificationId);
        if (notification != null) {
            notification.setRead(true);
            notification.setReadAt(java.time.LocalDateTime.now());
        }
    }

    public void markAllAsRead(Long userId) {
        notifications.values().stream()
                .filter(n -> n.getUser().getId().equals(userId) && !n.isRead())
                .forEach(n -> {
                    n.setRead(true);
                    n.setReadAt(java.time.LocalDateTime.now());
                });
    }

    public void sendAppointmentConfirmation(Appointment appointment) {
        User patientUser = appointment.getPatient().getUser();
        User doctorUser = appointment.getDoctor().getUser();

        // Notify patient
        createNotification(
                patientUser,
                "Appointment Confirmed",
                String.format("Your appointment with Dr. %s on %s has been confirmed.",
                        doctorUser.getFullName(),
                        appointment.getAppointmentDateTime().toString()),
                Notification.NotificationType.APPOINTMENT_CONFIRMED,
                appointment.getId().toString(),
                Notification.ReferenceType.APPOINTMENT
        );

        // Notify doctor
        createNotification(
                doctorUser,
                "New Appointment",
                String.format("New appointment with %s on %s.",
                        patientUser.getFullName(),
                        appointment.getAppointmentDateTime().toString()),
                Notification.NotificationType.APPOINTMENT_CONFIRMED,
                appointment.getId().toString(),
                Notification.ReferenceType.APPOINTMENT
        );

        // Send to message queue for async processing
        try {
            rabbitTemplate.convertAndSend(
                    RabbitMQConfig.APPOINTMENT_EXCHANGE,
                    RabbitMQConfig.APPOINTMENT_ROUTING_KEY,
                    Map.of("type", "APPOINTMENT_CONFIRMED", "appointmentId", appointment.getId())
            );
        } catch (Exception e) {
            log.warn("Failed to send to message queue: {}", e.getMessage());
        }
    }

    public void sendAppointmentCancellation(Appointment appointment) {
        User patientUser = appointment.getPatient().getUser();
        User doctorUser = appointment.getDoctor().getUser();

        createNotification(
                patientUser,
                "Appointment Cancelled",
                String.format("Your appointment with Dr. %s on %s has been cancelled.",
                        doctorUser.getFullName(),
                        appointment.getAppointmentDateTime().toString()),
                Notification.NotificationType.APPOINTMENT_CANCELLED,
                appointment.getId().toString(),
                Notification.ReferenceType.APPOINTMENT
        );

        createNotification(
                doctorUser,
                "Appointment Cancelled",
                String.format("Appointment with %s on %s has been cancelled.",
                        patientUser.getFullName(),
                        appointment.getAppointmentDateTime().toString()),
                Notification.NotificationType.APPOINTMENT_CANCELLED,
                appointment.getId().toString(),
                Notification.ReferenceType.APPOINTMENT
        );
    }

    public void sendAppointmentReminder(Appointment appointment) {
        User patientUser = appointment.getPatient().getUser();

        createNotification(
                patientUser,
                "Appointment Reminder",
                String.format("Reminder: You have an appointment with Dr. %s tomorrow at %s.",
                        appointment.getDoctor().getUser().getFullName(),
                        appointment.getAppointmentDateTime().toLocalTime().toString()),
                Notification.NotificationType.APPOINTMENT_REMINDER,
                appointment.getId().toString(),
                Notification.ReferenceType.APPOINTMENT
        );

        // Send email reminder
        try {
            emailService.sendAppointmentReminder(patientUser.getEmail(), appointment);
        } catch (Exception e) {
            log.warn("Failed to send email reminder: {}", e.getMessage());
        }
    }

    public void sendBillGenerated(Bill bill) {
        User patientUser = bill.getPatient().getUser();

        createNotification(
                patientUser,
                "New Bill Generated",
                String.format("A new bill of $%.2f has been generated. Bill Number: %s",
                        bill.getTotalAmount(),
                        bill.getBillNumber()),
                Notification.NotificationType.BILL_GENERATED,
                bill.getId().toString(),
                Notification.ReferenceType.BILL
        );
    }

    public void sendPaymentReceived(Bill bill, BigDecimal amount) {
        User patientUser = bill.getPatient().getUser();

        createNotification(
                patientUser,
                "Payment Received",
                String.format("Payment of $%.2f received for Bill %s. Remaining: $%.2f",
                        amount,
                        bill.getBillNumber(),
                        bill.getDueAmount()),
                Notification.NotificationType.PAYMENT_RECEIVED,
                bill.getId().toString(),
                Notification.ReferenceType.BILL
        );
    }

    public void sendAIHealthAlert(User user, String alertMessage) {
        createNotification(
                user,
                "Health Alert",
                alertMessage,
                Notification.NotificationType.AI_HEALTH_ALERT,
                null,
                null
        );
    }

    private Notification createNotification(User user, String title, String message,
                                            Notification.NotificationType type,
                                            String referenceId, Notification.ReferenceType referenceType) {
        Notification notification = Notification.builder()
                .id(notificationIdCounter++)
                .user(user)
                .title(title)
                .message(message)
                .type(type)
                .channel(Notification.NotificationChannel.IN_APP)
                .referenceId(referenceId)
                .referenceType(referenceType)
                .read(false)
                .sent(true)
                .sentAt(java.time.LocalDateTime.now())
                .build();

        notifications.put(notification.getId(), notification);

        // Send to message queue
        try {
            rabbitTemplate.convertAndSend(
                    RabbitMQConfig.NOTIFICATION_EXCHANGE,
                    RabbitMQConfig.NOTIFICATION_ROUTING_KEY,
                    Map.of("notificationId", notification.getId(), "userId", user.getId())
            );
        } catch (Exception e) {
            log.warn("Failed to send notification to queue: {}", e.getMessage());
        }

        return notification;
    }
}
