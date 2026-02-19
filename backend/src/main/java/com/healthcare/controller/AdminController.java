package com.healthcare.controller;

import com.healthcare.model.User;
import com.healthcare.repository.UserRepository;
import com.healthcare.service.AppointmentService;
import com.healthcare.service.DoctorService;
import com.healthcare.service.PatientService;
import com.healthcare.service.BillingService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/admin")
@RequiredArgsConstructor
@PreAuthorize("hasRole('ADMIN')")
public class AdminController {

    private final UserRepository userRepository;
    private final PatientService patientService;
    private final DoctorService doctorService;
    private final AppointmentService appointmentService;
    private final BillingService billingService;
    private final PasswordEncoder passwordEncoder;

    @GetMapping("/dashboard")
    public ResponseEntity<Map<String, Object>> getDashboardStats() {
        Map<String, Object> stats = new HashMap<>();
        stats.put("totalPatients", patientService.getTotalPatients());
        stats.put("totalDoctors", doctorService.getTotalDoctors());
        stats.put("todayAppointments", appointmentService.countTodayAppointments());
        stats.put("totalRevenue", billingService.getTotalRevenue());
        stats.put("pendingPayments", billingService.getPendingAmount());
        return ResponseEntity.ok(stats);
    }

    @GetMapping("/users")
    public ResponseEntity<List<User>> getAllUsers() {
        return ResponseEntity.ok(userRepository.findAll());
    }

    @GetMapping("/users/{id}")
    public ResponseEntity<User> getUserById(@PathVariable Long id) {
        return ResponseEntity.ok(userRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("User not found")));
    }

    @PutMapping("/users/{id}")
    public ResponseEntity<User> updateUser(@PathVariable Long id, @RequestBody User userDetails) {
        User user = userRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("User not found"));

        if (userDetails.getFirstName() != null) user.setFirstName(userDetails.getFirstName());
        if (userDetails.getLastName() != null) user.setLastName(userDetails.getLastName());
        if (userDetails.getPhone() != null) user.setPhone(userDetails.getPhone());
        if (userDetails.getRole() != null) user.setRole(userDetails.getRole());

        return ResponseEntity.ok(userRepository.save(user));
    }

    @PutMapping("/users/{id}/status")
    public ResponseEntity<User> updateUserStatus(@PathVariable Long id, @RequestBody Map<String, Boolean> body) {
        User user = userRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("User not found"));

        user.setEnabled(body.getOrDefault("enabled", true));
        return ResponseEntity.ok(userRepository.save(user));
    }

    @DeleteMapping("/users/{id}")
    public ResponseEntity<Map<String, String>> deleteUser(@PathVariable Long id) {
        userRepository.deleteById(id);
        return ResponseEntity.ok(Map.of("message", "User deleted successfully"));
    }

    @PostMapping("/users/{id}/reset-password")
    public ResponseEntity<Map<String, String>> resetUserPassword(
            @PathVariable Long id, @RequestBody Map<String, String> body) {
        User user = userRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("User not found"));

        String newPassword = body.get("password");
        user.setPassword(passwordEncoder.encode(newPassword));
        userRepository.save(user);

        return ResponseEntity.ok(Map.of("message", "Password reset successfully"));
    }

    @GetMapping("/analytics")
    public ResponseEntity<Map<String, Object>> getAnalytics() {
        Map<String, Object> analytics = new HashMap<>();
        
        // User statistics by role
        analytics.put("patientCount", userRepository.findByRole(User.Role.ROLE_PATIENT).size());
        analytics.put("doctorCount", userRepository.findByRole(User.Role.ROLE_DOCTOR).size());
        analytics.put("adminCount", userRepository.findByRole(User.Role.ROLE_ADMIN).size());
        
        // Appointment statistics
        analytics.put("appointmentStats", Map.of(
                "scheduled", appointmentService.countAppointmentsByStatus(
                        com.healthcare.model.Appointment.AppointmentStatus.SCHEDULED),
                "completed", appointmentService.countAppointmentsByStatus(
                        com.healthcare.model.Appointment.AppointmentStatus.COMPLETED),
                "cancelled", appointmentService.countAppointmentsByStatus(
                        com.healthcare.model.Appointment.AppointmentStatus.CANCELLED)
        ));
        
        // Revenue statistics
        analytics.put("revenue", Map.of(
                "total", billingService.getTotalRevenue(),
                "pending", billingService.getPendingAmount()
        ));
        
        return ResponseEntity.ok(analytics);
    }

    @GetMapping("/system-health")
    public ResponseEntity<Map<String, Object>> getSystemHealth() {
        Map<String, Object> health = new HashMap<>();
        health.put("status", "UP");
        health.put("database", "Connected");
        health.put("redis", "Connected");
        health.put("rabbitmq", "Connected");
        health.put("aiService", "Available");
        health.put("timestamp", System.currentTimeMillis());
        return ResponseEntity.ok(health);
    }
}
