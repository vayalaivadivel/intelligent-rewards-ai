package com.vayalai.rewards.customer.controller;

import com.vayalai.rewards.customer.dto.CreateCustomerRequest;
import com.vayalai.rewards.customer.dto.CustomerResponse;
import com.vayalai.rewards.customer.dto.UpdateCustomerStatusRequest;
import com.vayalai.rewards.customer.service.CustomerService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.net.URI;
import java.util.UUID;

@RestController
@RequestMapping("/api/v1/customers")
@Tag(name = "Customer Management", description = "Customer registration and retrieval APIs")
public class CustomerController {

    private final CustomerService customerService;

    public CustomerController(CustomerService customerService) {
        this.customerService = customerService;
    }

    @PostMapping
    @Operation(summary = "Register a new customer")
    public ResponseEntity<CustomerResponse> createCustomer(
            @Valid @RequestBody CreateCustomerRequest request) {

        CustomerResponse response = customerService.createCustomer(request);

        URI location = URI.create(
                "/api/v1/customers/" + response.id()
        );

        return ResponseEntity
                .created(location)
                .body(response);
    }

    @GetMapping("/{id}")
    @Operation(summary = "Get customer by ID")
    public ResponseEntity<CustomerResponse> getCustomerById(
            @PathVariable UUID id) {

        return ResponseEntity.ok(
                customerService.getCustomerById(id)
        );
    }

    @GetMapping("/reference/{customerReference}")
    @Operation(summary = "Get customer by business reference")
    public ResponseEntity<CustomerResponse> getCustomerByReference(
            @PathVariable String customerReference) {

        return ResponseEntity.ok(
                customerService.getCustomerByReference(customerReference)
        );
    }

    @PatchMapping("/{id}/status")
    @Operation(summary = "Update customer status")
    public ResponseEntity<CustomerResponse> updateCustomerStatus(
            @PathVariable UUID id,
            @Valid @RequestBody UpdateCustomerStatusRequest request) {

        return ResponseEntity.ok(
                customerService.updateCustomerStatus(id, request)
        );
    }
}