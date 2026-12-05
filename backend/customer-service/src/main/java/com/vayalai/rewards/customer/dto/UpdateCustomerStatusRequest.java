package com.vayalai.rewards.customer.dto;

import com.vayalai.rewards.customer.entity.CustomerStatus;
import jakarta.validation.constraints.NotNull;

public record UpdateCustomerStatusRequest(

        @NotNull(message = "Customer status is required")
        CustomerStatus status

) {
}