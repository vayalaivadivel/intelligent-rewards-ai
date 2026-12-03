package com.vayalai.rewards.transaction.dto;

import com.vayalai.rewards.transaction.entity.CardNetwork;
import com.vayalai.rewards.transaction.entity.RewardStatus;
import com.vayalai.rewards.transaction.entity.TransactionStatus;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.UUID;

public record TransactionResponse(
        UUID id,
        String transactionReference,
        UUID customerId,
        CardNetwork cardNetwork,
        String merchantId,
        String merchantName,
        BigDecimal transactionAmount,
        String currency,
        TransactionStatus transactionStatus,
        RewardStatus rewardStatus,
        Instant transactionTimestamp,
        Instant createdAt
) {
}