
package com.vayalai.rewards.transaction.service;

import com.vayalai.rewards.transaction.dto.RewardCalculatedEvent;
import com.vayalai.rewards.transaction.entity.CardTransaction;
import com.vayalai.rewards.transaction.entity.RewardStatus;
import com.vayalai.rewards.transaction.repository.CardTransactionRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.UUID;

@Service
public class RewardStatusUpdateService {

    private static final Logger log =
            LoggerFactory.getLogger(RewardStatusUpdateService.class);

    private final CardTransactionRepository transactionRepository;

    public RewardStatusUpdateService(
            CardTransactionRepository transactionRepository) {
        this.transactionRepository = transactionRepository;
    }

    @Transactional
    public void updateRewardStatus(RewardCalculatedEvent event) {

        UUID transactionId = event.transactionId();

        CardTransaction transaction = transactionRepository
                .findById(transactionId)
                .orElseThrow(() -> new IllegalStateException(
                        "Transaction not found: " + transactionId
                ));

        RewardStatus newStatus = mapRewardStatus(event.rewardStatus());

        if (transaction.getRewardStatus() == newStatus) {
            log.info(
                    "Transaction {} already has reward status {}. Skipping duplicate event.",
                    transactionId,
                    newStatus
            );
            return;
        }

        transaction.updateRewardStatus(newStatus);

        log.info(
                "Updated transaction {} reward status to {}",
                transactionId,
                newStatus
        );
    }

    private RewardStatus mapRewardStatus(String rewardStatus) {

        if (rewardStatus == null) {
            throw new IllegalArgumentException(
                    "Reward status cannot be null"
            );
        }

        return switch (rewardStatus.toUpperCase()) {
            case "CALCULATED" -> RewardStatus.APPROVED;
            case "REJECTED" -> RewardStatus.REJECTED;
            default -> throw new IllegalArgumentException(
                    "Unsupported reward status: " + rewardStatus
            );
        };
    }
}