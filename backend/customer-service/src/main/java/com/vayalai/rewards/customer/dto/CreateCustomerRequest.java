package com.vayalai.rewards.customer.dto;

import jakarta.validation.constraints.*;

import java.time.LocalDate;

public record CreateCustomerRequest(

        @NotBlank(message = "First name is required")
        @Size(max = 100, message = "First name cannot exceed 100 characters")
        String firstName,

        @NotBlank(message = "Last name is required")
        @Size(max = 100, message = "Last name cannot exceed 100 characters")
        String lastName,

        @NotBlank(message = "Email is required")
        @Email(message = "Invalid email format")
        @Size(max = 255, message = "Email cannot exceed 255 characters")
        String email,

        @NotBlank(message = "Phone number is required")
        @Pattern(
                regexp = "^\\+?[1-9]\\d{7,19}$",
                message = "Invalid phone number format"
        )
        String phoneNumber,

        @Past(message = "Date of birth must be in the past")
        LocalDate dateOfBirth

) {
}