package com.vayalai.rewards.customer.dto;

import com.vayalai.rewards.customer.entity.CustomerStatus;

import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.util.UUID;

public record CustomerResponse(

        UUID id,
        String customerReference,
        String firstName,
        String lastName,
        String email,
        String phoneNumber,
        LocalDate dateOfBirth,
        CustomerStatus status,
        OffsetDateTime createdAt,
        OffsetDateTime updatedAt

) {
}