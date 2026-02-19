package com.healthcare.service;

import com.healthcare.model.Appointment;
import jakarta.mail.MessagingException;
import jakarta.mail.internet.MimeMessage;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.mail.javamail.MimeMessageHelper;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
@Slf4j
public class EmailService {

    private final JavaMailSender mailSender;

    @Value("${spring.mail.username:noreply@healthcare.com}")
    private String fromEmail;

    @Async
    public void sendEmail(String to, String subject, String htmlContent) {
        try {
            MimeMessage message = mailSender.createMimeMessage();
            MimeMessageHelper helper = new MimeMessageHelper(message, true, "UTF-8");

            helper.setFrom(fromEmail);
            helper.setTo(to);
            helper.setSubject(subject);
            helper.setText(htmlContent, true);

            mailSender.send(message);
            log.info("Email sent successfully to: {}", to);
        } catch (MessagingException e) {
            log.error("Failed to send email to {}: {}", to, e.getMessage());
        }
    }

    @Async
    public void sendWelcomeEmail(String to, String firstName) {
        String subject = "Welcome to Healthcare AI Platform";
        String content = String.format("""
            <html>
            <body>
                <h2>Welcome to Healthcare AI Platform, %s!</h2>
                <p>Thank you for registering with us. We're excited to have you on board.</p>
                <p>With our platform, you can:</p>
                <ul>
                    <li>Book appointments with qualified doctors</li>
                    <li>Access AI-powered health insights</li>
                    <li>Manage your medical records</li>
                    <li>Get prescription refills</li>
                </ul>
                <p>If you have any questions, feel free to contact our support team.</p>
                <p>Best regards,<br>Healthcare AI Team</p>
            </body>
            </html>
            """, firstName);

        sendEmail(to, subject, content);
    }

    @Async
    public void sendAppointmentReminder(String to, Appointment appointment) {
        String subject = "Appointment Reminder - Healthcare AI Platform";
        String content = String.format("""
            <html>
            <body>
                <h2>Appointment Reminder</h2>
                <p>This is a reminder for your upcoming appointment:</p>
                <table style="border-collapse: collapse; margin: 20px 0;">
                    <tr>
                        <td style="padding: 10px; border: 1px solid #ddd;"><strong>Doctor:</strong></td>
                        <td style="padding: 10px; border: 1px solid #ddd;">Dr. %s</td>
                    </tr>
                    <tr>
                        <td style="padding: 10px; border: 1px solid #ddd;"><strong>Specialization:</strong></td>
                        <td style="padding: 10px; border: 1px solid #ddd;">%s</td>
                    </tr>
                    <tr>
                        <td style="padding: 10px; border: 1px solid #ddd;"><strong>Date & Time:</strong></td>
                        <td style="padding: 10px; border: 1px solid #ddd;">%s</td>
                    </tr>
                    <tr>
                        <td style="padding: 10px; border: 1px solid #ddd;"><strong>Type:</strong></td>
                        <td style="padding: 10px; border: 1px solid #ddd;">%s</td>
                    </tr>
                </table>
                %s
                <p>Please arrive 15 minutes before your scheduled time.</p>
                <p>Best regards,<br>Healthcare AI Team</p>
            </body>
            </html>
            """,
                appointment.getDoctor().getUser().getFullName(),
                appointment.getDoctor().getSpecialization(),
                appointment.getAppointmentDateTime().toString(),
                appointment.getType().name(),
                appointment.getMeetingLink() != null ?
                        "<p><strong>Meeting Link:</strong> <a href=\"" + appointment.getMeetingLink() + "\">" + appointment.getMeetingLink() + "</a></p>" : ""
        );

        sendEmail(to, subject, content);
    }

    @Async
    public void sendPasswordResetEmail(String to, String resetToken) {
        String subject = "Password Reset - Healthcare AI Platform";
        String resetLink = "http://localhost:3000/reset-password?token=" + resetToken;
        String content = String.format("""
            <html>
            <body>
                <h2>Password Reset Request</h2>
                <p>We received a request to reset your password.</p>
                <p>Click the link below to reset your password:</p>
                <p><a href="%s" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Reset Password</a></p>
                <p>This link will expire in 24 hours.</p>
                <p>If you didn't request this, please ignore this email.</p>
                <p>Best regards,<br>Healthcare AI Team</p>
            </body>
            </html>
            """, resetLink);

        sendEmail(to, subject, content);
    }
}
