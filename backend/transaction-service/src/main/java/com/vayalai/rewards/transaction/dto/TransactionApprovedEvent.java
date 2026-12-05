package com.vayalai.rewards.transaction.dto;

import com.vayalai.rewards.transaction.entity.CardNetwork;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.UUID;

public record TransactionApprovedEvent(
        UUID eventId,
        String eventType,
        int eventVersion,
        UUID transactionId,
        String transactionReference,
        UUID customerId,
        BigDecimal transactionAmount,
        String currency,
        CardNetwork cardNetwork,
        Instant occurredAt
) {
}
