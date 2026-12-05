package com.vayalai.rewards.transaction.service;

import com.vayalai.rewards.transaction.entity.Customer;
import com.vayalai.rewards.transaction.entity.CustomerStatus;
import com.vayalai.rewards.transaction.repository.CustomerRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.UUID;

@Service
public class CustomerStatusService {

    private final CustomerRepository customerRepository;

    public CustomerStatusService(CustomerRepository customerRepository) {
        this.customerRepository = customerRepository;
    }

    @Transactional
    public void updateCustomerStatus(
            UUID customerId,
            CustomerStatus newStatus,
            Instant occurredAt) {

        Customer customer = customerRepository.findById(customerId)
                .orElse(null);

        if (customer == null) {
            customer = new Customer(customerId, newStatus, occurredAt);
        } else {
            // Ignore an older status event.
            if (occurredAt.isBefore(customer.getStatusUpdatedAt())) {
                return;
            }

            customer.updateStatus(newStatus, occurredAt);
        }

        customerRepository.save(customer);
    }
}
