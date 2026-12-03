package com.vayalai.rewards.transaction.dto;

import com.vayalai.rewards.transaction.entity.CardNetwork;
import com.vayalai.rewards.transaction.entity.TransactionStatus;
import jakarta.validation.constraints.*;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.UUID;

public record CreateTransactionRequest(

        @NotBlank
        @Size(max = 64)
        String transactionReference,

        @NotNull
        UUID customerId,

        @NotNull
        CardNetwork cardNetwork,

        @NotBlank
        @Size(max = 64)
        String merchantId,

        @NotBlank
        @Size(max = 150)
        String merchantName,

        @NotNull
        @DecimalMin(value = "0.01")
        @Digits(integer = 17, fraction = 2)
        BigDecimal transactionAmount,

        @NotBlank
        @Pattern(regexp = "^[A-Z]{3}$",
                message = "Currency must be a 3-letter uppercase code")
        String currency,

        @NotNull
        TransactionStatus transactionStatus,

        @NotNull
        Instant transactionTimestamp
) {
}