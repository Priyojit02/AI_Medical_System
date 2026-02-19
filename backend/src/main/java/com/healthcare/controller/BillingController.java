package com.healthcare.controller;

import com.healthcare.model.Bill;
import com.healthcare.service.BillingService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.math.BigDecimal;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/billing")
@RequiredArgsConstructor
public class BillingController {

    private final BillingService billingService;

    @GetMapping
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<List<Bill>> getAllBills() {
        return ResponseEntity.ok(billingService.getAllBills());
    }

    @GetMapping("/{id}")
    public ResponseEntity<Bill> getBillById(@PathVariable Long id) {
        return ResponseEntity.ok(billingService.getBillById(id));
    }

    @GetMapping("/patient/{patientId}")
    public ResponseEntity<List<Bill>> getBillsByPatient(@PathVariable Long patientId) {
        return ResponseEntity.ok(billingService.getBillsByPatient(patientId));
    }

    @GetMapping("/patient/{patientId}/pending")
    public ResponseEntity<List<Bill>> getPendingBills(@PathVariable Long patientId) {
        return ResponseEntity.ok(billingService.getPendingBills(patientId));
    }

    @PostMapping
    @PreAuthorize("hasAnyRole('DOCTOR', 'ADMIN')")
    public ResponseEntity<Bill> createBill(@RequestBody Map<String, Object> request) {
        Long patientId = Long.valueOf(request.get("patientId").toString());
        @SuppressWarnings("unchecked")
        List<Map<String, Object>> itemsData = (List<Map<String, Object>>) request.get("items");

        List<Bill.BillItem> items = itemsData.stream()
                .map(item -> new Bill.BillItem(
                        (String) item.get("description"),
                        Integer.parseInt(item.get("quantity").toString()),
                        new BigDecimal(item.get("unitPrice").toString()),
                        new BigDecimal(item.get("totalPrice").toString())
                ))
                .toList();

        return ResponseEntity.ok(billingService.createBill(patientId, null, items));
    }

    @PostMapping("/{id}/pay")
    public ResponseEntity<Bill> processPayment(
            @PathVariable Long id,
            @RequestBody Map<String, Object> request) {
        BigDecimal amount = new BigDecimal(request.get("amount").toString());
        Bill.PaymentMethod paymentMethod = Bill.PaymentMethod.valueOf(
                request.get("paymentMethod").toString());
        String transactionId = (String) request.getOrDefault("transactionId", null);

        return ResponseEntity.ok(billingService.processPayment(id, amount, paymentMethod, transactionId));
    }

    @PostMapping("/{id}/insurance")
    @PreAuthorize("hasAnyRole('ADMIN')")
    public ResponseEntity<Bill> applyInsurance(
            @PathVariable Long id,
            @RequestBody Map<String, Object> request) {
        String claimNumber = (String) request.get("claimNumber");
        BigDecimal coverage = new BigDecimal(request.get("coverage").toString());

        return ResponseEntity.ok(billingService.applyInsurance(id, claimNumber, coverage));
    }

    @PostMapping("/{id}/discount")
    @PreAuthorize("hasAnyRole('ADMIN')")
    public ResponseEntity<Bill> applyDiscount(
            @PathVariable Long id,
            @RequestBody Map<String, Object> request) {
        BigDecimal discount = new BigDecimal(request.get("discount").toString());

        return ResponseEntity.ok(billingService.applyDiscount(id, discount));
    }

    @GetMapping("/stats")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Map<String, Object>> getBillingStats() {
        return ResponseEntity.ok(Map.of(
                "totalRevenue", billingService.getTotalRevenue(),
                "pendingAmount", billingService.getPendingAmount()
        ));
    }
}
