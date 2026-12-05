package com.vayalai.rewards.customer.service;

import com.vayalai.rewards.customer.dto.CreateCustomerRequest;
import com.vayalai.rewards.customer.dto.CustomerResponse;
import com.vayalai.rewards.customer.dto.CustomerStatusChangedEvent;
import com.vayalai.rewards.customer.dto.UpdateCustomerStatusRequest;
import com.vayalai.rewards.customer.entity.Customer;
import com.vayalai.rewards.customer.entity.CustomerOutboxEvent;
import com.vayalai.rewards.customer.entity.CustomerStatus;
import com.vayalai.rewards.customer.exception.CustomerNotFoundException;
import com.vayalai.rewards.customer.exception.DuplicateCustomerException;
import com.vayalai.rewards.customer.repository.CustomerOutboxEventRepository;
import com.vayalai.rewards.customer.repository.CustomerRepository;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.ObjectMapper;

import java.time.OffsetDateTime;
import java.util.UUID;

@Service
@Transactional
public class CustomerService {

    private final CustomerRepository customerRepository;
    private final CustomerOutboxEventRepository outboxEventRepository;
    private final ObjectMapper objectMapper;
    private final String customerStatusChangedTopic;

    public CustomerService(CustomerRepository customerRepository, CustomerOutboxEventRepository outboxEventRepository, ObjectMapper objectMapper, @Value("${app.kafka.topics.customer-status-changed}") String customerStatusChangedTopic) {

        this.customerRepository = customerRepository;
        this.outboxEventRepository = outboxEventRepository;
        this.objectMapper = objectMapper;
        this.customerStatusChangedTopic = customerStatusChangedTopic;
    }

    public CustomerResponse createCustomer(CreateCustomerRequest request) {

        String email = normalizeEmail(request.email());
        String phoneNumber = normalizePhoneNumber(request.phoneNumber());

        if (customerRepository.existsByEmail(email)) {
            throw new DuplicateCustomerException("Customer already exists with email: " + email);
        }

        if (customerRepository.existsByPhoneNumber(phoneNumber)) {
            throw new DuplicateCustomerException("Customer already exists with phone number: " + phoneNumber);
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

        Customer customer = customerRepository.findById(id).orElseThrow(() -> new CustomerNotFoundException("Customer not found with ID: " + id));

        return toResponse(customer);
    }

    @Transactional(readOnly = true)
    public CustomerResponse getCustomerByReference(String customerReference) {

        Customer customer = customerRepository.findByCustomerReference(customerReference).orElseThrow(() -> new CustomerNotFoundException("Customer not found with reference: " + customerReference));

        return toResponse(customer);
    }

    public CustomerResponse updateCustomerStatus(UUID customerId, UpdateCustomerStatusRequest request) {

        Customer customer = customerRepository.findById(customerId).orElseThrow(() -> new CustomerNotFoundException("Customer not found with ID: " + customerId));

        CustomerStatus oldStatus = customer.getStatus();
        CustomerStatus newStatus = request.status();

        // Avoid creating unnecessary events for unchanged status.
        if (oldStatus == newStatus) {
            return toResponse(customer);
        }

        customer.setStatus(newStatus);

        Customer savedCustomer = customerRepository.save(customer);

        CustomerStatusChangedEvent event = new CustomerStatusChangedEvent(UUID.randomUUID(), "CustomerStatusChanged", 1, savedCustomer.getId(), oldStatus.name(), newStatus.name(), OffsetDateTime.now());

        try {
            String payload = objectMapper.writeValueAsString(event);

            CustomerOutboxEvent outboxEvent = new CustomerOutboxEvent(event.eventId(), "Customer", savedCustomer.getId(), "CustomerStatusChanged", 1, customerStatusChangedTopic, payload);

            outboxEventRepository.save(outboxEvent);

        } catch (JacksonException exception) {
            throw new IllegalStateException("Failed to serialize CustomerStatusChanged event", exception);
        }

        return toResponse(savedCustomer);
    }

    private String generateCustomerReference() {
        return "CUST-" + UUID.randomUUID().toString().replace("-", "").substring(0, 12).toUpperCase();
    }

    private String normalizeEmail(String email) {
        return email.trim().toLowerCase(java.util.Locale.ROOT);
    }

    private String normalizePhoneNumber(String phoneNumber) {
        return phoneNumber.trim();
    }

    private CustomerResponse toResponse(Customer customer) {

        return new CustomerResponse(customer.getId(), customer.getCustomerReference(), customer.getFirstName(), customer.getLastName(), customer.getEmail(), customer.getPhoneNumber(), customer.getDateOfBirth(), customer.getStatus(), customer.getCreatedAt(), customer.getUpdatedAt());
    }
}