package com.vayalai.rewards.reward.dto;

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
    String cardNetwork,
    Instant occurredAt
) {
}
