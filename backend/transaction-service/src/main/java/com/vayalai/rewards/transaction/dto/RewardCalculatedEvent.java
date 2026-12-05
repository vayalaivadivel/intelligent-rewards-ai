package com.vayalai.rewards.transaction.dto;

import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.util.UUID;

public record RewardCalculatedEvent(
    UUID eventId,
    String eventType,
    int eventVersion,
    UUID rewardId,
    String rewardReference,
    UUID transactionId,
    UUID customerId,
    BigDecimal transactionAmount,
    String currency,
    Integer pointsEarned,
    String rewardStatus,
    OffsetDateTime occurredAt
) {
}
