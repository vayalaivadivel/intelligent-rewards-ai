package com.vayalai.rewards.customer.service;

import com.vayalai.rewards.customer.dto.CreateCustomerRequest;
import com.vayalai.rewards.customer.dto.CustomerResponse;
import com.vayalai.rewards.customer.entity.Customer;
import com.vayalai.rewards.customer.entity.CustomerStatus;
import com.vayalai.rewards.customer.exception.CustomerNotFoundException;
import com.vayalai.rewards.customer.exception.DuplicateCustomerException;
import com.vayalai.rewards.customer.repository.CustomerRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.UUID;

@Service
@Transactional
public class CustomerService {

    private final CustomerRepository customerRepository;

    public CustomerService(CustomerRepository customerRepository) {
        this.customerRepository = customerRepository;
    }

    public CustomerResponse createCustomer(CreateCustomerRequest request) {

        String email = normalizeEmail(request.email());
        String phoneNumber = normalizePhoneNumber(request.phoneNumber());

        if (customerRepository.existsByEmail(email)) {
            throw new DuplicateCustomerException(
                    "Customer already exists with email: " + email
            );
        }

        if (customerRepository.existsByPhoneNumber(phoneNumber)) {
            throw new DuplicateCustomerException(
                    "Customer already exists with phone number: " + phoneNumber
            );
        }

        Customer customer = new Customer();

        customer.setCustomerReference(generateCustomerReference());
        customer.setFirstName(request.firstName().trim());
        customer.setLastName(request.lastName().trim());
        customer.setEmail(email);
        customer.setPhoneNumber(phoneNumber);
        customer.setDateOfBirth(request.dateOfBirth());
        customer.setStatus(CustomerStatus.ACTIVE);

        Customer savedCustomer = customerRepository.save(customer);

        return toResponse(savedCustomer);
    }

    @Transactional(readOnly = true)
    public CustomerResponse getCustomerById(UUID id) {

        Customer customer = customerRepository.findById(id)
                .orElseThrow(() ->
                        new CustomerNotFoundException(
                                "Customer not found with ID: " + id
                        )
                );

        return toResponse(customer);
    }

    @Transactional(readOnly = true)
    public CustomerResponse getCustomerByReference(String customerReference) {

        Customer customer = customerRepository
                .findByCustomerReference(customerReference)
                .orElseThrow(() ->
                        new CustomerNotFoundException(
                                "Customer not found with reference: " + customerReference
                        )
                );

        return toResponse(customer);
    }

    private String generateCustomerReference() {
        return "CUST-" + UUID.randomUUID()
                .toString()
                .replace("-", "")
                .substring(0, 12)
                .toUpperCase();
    }

    private String normalizeEmail(String email) {
        return email.trim().toLowerCase(java.util.Locale.ROOT);
    }

    private String normalizePhoneNumber(String phoneNumber) {
        return phoneNumber.trim();
    }

    private CustomerResponse toResponse(Customer customer) {

        return new CustomerResponse(
                customer.getId(),
                customer.getCustomerReference(),
                customer.getFirstName(),
                customer.getLastName(),
                customer.getEmail(),
                customer.getPhoneNumber(),
                customer.getDateOfBirth(),
                customer.getStatus(),
                customer.getCreatedAt(),
                customer.getUpdatedAt()
        );
    }
}