package com.vayalai.rewards.reward.dto;

import jakarta.validation.constraints.*;
import java.math.BigDecimal;
import java.util.UUID;

public record CalculateRewardRequest(
    @NotNull UUID transactionId,
    @NotNull UUID customerId,
    @NotNull @DecimalMin(value = "0.00", inclusive = false)
    @Digits(integer = 17, fraction = 2)
    BigDecimal transactionAmount,
    @NotBlank @Pattern(regexp = "^[A-Z]{3}$")
    String currency
) {
}
