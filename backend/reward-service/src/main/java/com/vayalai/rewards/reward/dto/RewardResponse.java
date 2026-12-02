package com.vayalai.rewards.reward.dto;

import com.vayalai.rewards.reward.entity.RewardStatus;
import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.util.UUID;

public record RewardResponse(
    UUID id,
    String rewardReference,
    UUID transactionId,
    UUID customerId,
    BigDecimal transactionAmount,
    String currency,
    Integer pointsEarned,
    RewardStatus rewardStatus,
    OffsetDateTime createdAt,
    OffsetDateTime updatedAt
) {
}
