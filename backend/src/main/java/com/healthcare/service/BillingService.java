package com.healthcare.service;

import com.healthcare.exception.ResourceNotFoundException;
import com.healthcare.model.Appointment;
import com.healthcare.model.Bill;
import com.healthcare.model.Patient;
import com.healthcare.repository.PatientRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.*;

@Service
@RequiredArgsConstructor
@Slf4j
public class BillingService {

    private final PatientRepository patientRepository;
    private final NotificationService notificationService;

    // In-memory storage for demo - replace with repository in production
    private final Map<Long, Bill> bills = new HashMap<>();
    private Long billIdCounter = 1L;

    public List<Bill> getAllBills() {
        return new ArrayList<>(bills.values());
    }

    public Bill getBillById(Long id) {
        Bill bill = bills.get(id);
        if (bill == null) {
            throw new ResourceNotFoundException("Bill", "id", id);
        }
        return bill;
    }

    public List<Bill> getBillsByPatient(Long patientId) {
        return bills.values().stream()
                .filter(b -> b.getPatient().getId().equals(patientId))
                .toList();
    }

    public List<Bill> getPendingBills(Long patientId) {
        return bills.values().stream()
                .filter(b -> b.getPatient().getId().equals(patientId))
                .filter(b -> b.getStatus() == Bill.BillStatus.PENDING || 
                            b.getStatus() == Bill.BillStatus.PARTIALLY_PAID)
                .toList();
    }

    @Transactional
    public Bill createBill(Long patientId, Appointment appointment, List<Bill.BillItem> items) {
        Patient patient = patientRepository.findById(patientId)
                .orElseThrow(() -> new ResourceNotFoundException("Patient", "id", patientId));

        BigDecimal subtotal = items.stream()
                .map(Bill.BillItem::getTotalPrice)
                .reduce(BigDecimal.ZERO, BigDecimal::add);

        BigDecimal tax = subtotal.multiply(new BigDecimal("0.10")); // 10% tax
        BigDecimal totalAmount = subtotal.add(tax);

        Bill bill = Bill.builder()
                .id(billIdCounter++)
                .billNumber(generateBillNumber())
                .patient(patient)
                .appointment(appointment)
                .items(items)
                .subtotal(subtotal)
                .tax(tax)
                .totalAmount(totalAmount)
                .dueAmount(totalAmount)
                .status(Bill.BillStatus.PENDING)
                .dueDate(LocalDateTime.now().plusDays(30))
                .build();

        bills.put(bill.getId(), bill);

        // Send notification
        notificationService.sendBillGenerated(bill);

        return bill;
    }

    @Transactional
    public Bill processPayment(Long billId, BigDecimal amount, Bill.PaymentMethod paymentMethod, String transactionId) {
        Bill bill = getBillById(billId);

        BigDecimal newPaidAmount = bill.getPaidAmount().add(amount);
        bill.setPaidAmount(newPaidAmount);
        bill.setDueAmount(bill.getTotalAmount().subtract(newPaidAmount));
        bill.setPaymentMethod(paymentMethod);
        bill.setTransactionId(transactionId);
        bill.setPaidAt(LocalDateTime.now());

        if (bill.getDueAmount().compareTo(BigDecimal.ZERO) <= 0) {
            bill.setStatus(Bill.BillStatus.PAID);
        } else {
            bill.setStatus(Bill.BillStatus.PARTIALLY_PAID);
        }

        bills.put(bill.getId(), bill);

        // Send payment confirmation notification
        notificationService.sendPaymentReceived(bill, amount);

        return bill;
    }

    @Transactional
    public Bill applyInsurance(Long billId, String claimNumber, BigDecimal coverage) {
        Bill bill = getBillById(billId);

        bill.setInsuranceClaimNumber(claimNumber);
        bill.setInsuranceCoverage(coverage);
        bill.setDueAmount(bill.getTotalAmount().subtract(coverage).subtract(bill.getPaidAmount()));

        if (bill.getDueAmount().compareTo(BigDecimal.ZERO) <= 0) {
            bill.setStatus(Bill.BillStatus.PAID);
        }

        bills.put(bill.getId(), bill);

        return bill;
    }

    @Transactional
    public Bill applyDiscount(Long billId, BigDecimal discount) {
        Bill bill = getBillById(billId);

        bill.setDiscount(discount);
        BigDecimal newTotal = bill.getSubtotal().add(bill.getTax()).subtract(discount);
        bill.setTotalAmount(newTotal);
        bill.setDueAmount(newTotal.subtract(bill.getPaidAmount()).subtract(bill.getInsuranceCoverage()));

        bills.put(bill.getId(), bill);

        return bill;
    }

    private String generateBillNumber() {
        return "BILL-" + System.currentTimeMillis() + "-" + new Random().nextInt(1000);
    }

    public BigDecimal getTotalRevenue() {
        return bills.values().stream()
                .filter(b -> b.getStatus() == Bill.BillStatus.PAID)
                .map(Bill::getTotalAmount)
                .reduce(BigDecimal.ZERO, BigDecimal::add);
    }

    public BigDecimal getPendingAmount() {
        return bills.values().stream()
                .filter(b -> b.getStatus() == Bill.BillStatus.PENDING || 
                            b.getStatus() == Bill.BillStatus.PARTIALLY_PAID)
                .map(Bill::getDueAmount)
                .reduce(BigDecimal.ZERO, BigDecimal::add);
    }
}
