package com.vayalai.rewards.customer.service;

import com.vayalai.rewards.customer.dto.CreateCustomerRequest;
import com.vayalai.rewards.customer.dto.CustomerResponse;
import com.vayalai.rewards.customer.exception.CustomerNotFoundException;
import com.vayalai.rewards.customer.exception.DuplicateCustomerException;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest
@ActiveProfiles("test")
@Transactional
class CustomerServiceTests {

    @Autowired
    private CustomerService customerService;

    private CreateCustomerRequest createRequest(
            String email,
            String phoneNumber) {

        return new CreateCustomerRequest(
                "Vadivel",
                "Kumar",
                email,
                phoneNumber,
                LocalDate.of(1980, 5, 15)
        );
    }

    @Test
    void shouldRegisterCustomerSuccessfully() {

        CreateCustomerRequest request = createRequest(
                "customer1@example.com",
                "+919876543210"
        );

        CustomerResponse response =
                customerService.createCustomer(request);

        assertNotNull(response.id());
        assertNotNull(response.customerReference());
        assertEquals("CUST-", response.customerReference().substring(0, 5));
        assertEquals("customer1@example.com", response.email());
        assertEquals("+919876543210", response.phoneNumber());
        assertEquals("Vadivel", response.firstName());
        assertEquals("Kumar", response.lastName());
        assertEquals("ACTIVE", response.status().name());
        assertNotNull(response.createdAt());
        assertNotNull(response.updatedAt());
    }

    @Test
    void shouldNormalizeEmailBeforeRegistration() {

        CreateCustomerRequest request = createRequest(
                "  CUSTOMER2@EXAMPLE.COM  ",
                "+919876543211"
        );

        CustomerResponse response =
                customerService.createCustomer(request);

        assertEquals("customer2@example.com", response.email());
    }

    @Test
    void shouldRejectDuplicateEmail() {

        customerService.createCustomer(
                createRequest("duplicate@example.com", "+919876543212")
        );

        CreateCustomerRequest duplicateRequest = createRequest(
                "DUPLICATE@example.com",
                "+919876543213"
        );

        assertThrows(
                DuplicateCustomerException.class,
                () -> customerService.createCustomer(duplicateRequest)
        );
    }

    @Test
    void shouldRejectDuplicatePhoneNumber() {

        customerService.createCustomer(
                createRequest("customer3@example.com", "+919876543214")
        );

        CreateCustomerRequest duplicateRequest = createRequest(
                "customer4@example.com",
                "+919876543214"
        );

        assertThrows(
                DuplicateCustomerException.class,
                () -> customerService.createCustomer(duplicateRequest)
        );
    }

    @Test
    void shouldRetrieveCustomerById() {

        CustomerResponse created = customerService.createCustomer(
                createRequest("customer5@example.com", "+919876543215")
        );

        CustomerResponse retrieved =
                customerService.getCustomerById(created.id());

        assertEquals(created.id(), retrieved.id());
        assertEquals(created.email(), retrieved.email());
    }

    @Test
    void shouldRetrieveCustomerByReference() {

        CustomerResponse created = customerService.createCustomer(
                createRequest("customer6@example.com", "+919876543216")
        );

        CustomerResponse retrieved =
                customerService.getCustomerByReference(
                        created.customerReference()
                );

        assertEquals(
                created.customerReference(),
                retrieved.customerReference()
        );
    }

    @Test
    void shouldThrowExceptionWhenCustomerDoesNotExist() {

        UUID unknownId = UUID.randomUUID();

        assertThrows(
                CustomerNotFoundException.class,
                () -> customerService.getCustomerById(unknownId)
        );
    }
}