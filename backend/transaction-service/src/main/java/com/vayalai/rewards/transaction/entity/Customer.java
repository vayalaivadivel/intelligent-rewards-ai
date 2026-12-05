package com.vayalai.rewards.transaction.entity;

import jakarta.persistence.*;

import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "customer")
public class Customer {

    @Id
    @Column(name = "customer_id", nullable = false, updatable = false)
    private UUID customerId;

    @Enumerated(EnumType.STRING)
    @Column(name = "customer_status", nullable = false, length = 30)
    private CustomerStatus customerStatus;

    @Column(name = "status_updated_at", nullable = false)
    private Instant statusUpdatedAt;

    @Column(name = "created_at", nullable = false, updatable = false)
    private Instant createdAt;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;

    protected Customer() {
    }

    public Customer(UUID customerId, CustomerStatus customerStatus,
                    Instant statusUpdatedAt) {
        this.customerId = customerId;
        this.customerStatus = customerStatus;
        this.statusUpdatedAt = statusUpdatedAt;
        this.createdAt = Instant.now();
        this.updatedAt = Instant.now();
    }

    public void updateStatus(CustomerStatus customerStatus,
                             Instant statusUpdatedAt) {
        this.customerStatus = customerStatus;
        this.statusUpdatedAt = statusUpdatedAt;
        this.updatedAt = Instant.now();
    }

    public UUID getCustomerId() {
        return customerId;
    }

    public CustomerStatus getCustomerStatus() {
        return customerStatus;
    }

    public Instant getStatusUpdatedAt() {
        return statusUpdatedAt;
    }

    public Instant getCreatedAt() {
        return createdAt;
    }

    public Instant getUpdatedAt() {
        return updatedAt;
    }
}
