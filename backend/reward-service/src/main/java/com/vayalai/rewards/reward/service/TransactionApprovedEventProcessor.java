package com.vayalai.rewards.reward.service;

import com.vayalai.rewards.reward.dto.RewardCalculatedEvent;
import com.vayalai.rewards.reward.dto.TransactionApprovedEvent;
import com.vayalai.rewards.reward.entity.Reward;
import com.vayalai.rewards.reward.entity.RewardOutboxEvent;
import com.vayalai.rewards.reward.entity.RewardStatus;
import com.vayalai.rewards.reward.repository.RewardOutboxRepository;
import com.vayalai.rewards.reward.repository.RewardRepository;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.OffsetDateTime;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.ObjectMapper;

@Service
public class TransactionApprovedEventProcessor {

    private static final BigDecimal AMOUNT_PER_POINT =
        new BigDecimal("100");

    private final RewardRepository rewardRepository;
    private final RewardOutboxRepository rewardOutboxRepository;
    private final ObjectMapper objectMapper;
    private final String rewardCalculatedTopic;

    public TransactionApprovedEventProcessor(
        RewardRepository rewardRepository,
        RewardOutboxRepository rewardOutboxRepository,
        ObjectMapper objectMapper,
        @Value("${app.kafka.topics.reward-calculated}")
        String rewardCalculatedTopic
    ) {
        this.rewardRepository = rewardRepository;
        this.rewardOutboxRepository = rewardOutboxRepository;
        this.objectMapper = objectMapper;
        this.rewardCalculatedTopic = rewardCalculatedTopic;
    }

    @Transactional
    public void process(TransactionApprovedEvent event) {

        validate(event);

        // Idempotency: do not create another reward for the same transaction.
        if (rewardRepository.findByTransactionId(event.transactionId()).isPresent()) {
            return;
        }

        int points = event.transactionAmount()
            .divide(AMOUNT_PER_POINT, 0, RoundingMode.DOWN)
            .intValueExact();

        Reward reward = new Reward();
        reward.setRewardReference(
            "RWD-" + UUID.randomUUID()
                .toString()
                .replace("-", "")
                .substring(0, 12)
                .toUpperCase()
        );
        reward.setTransactionId(event.transactionId());
        reward.setCustomerId(event.customerId());
        reward.setTransactionAmount(event.transactionAmount());
        reward.setCurrency(event.currency());
        reward.setPointsEarned(points);
        reward.setRewardStatus(RewardStatus.CALCULATED);

        // Flush to ensure the generated reward ID is available.
        Reward savedReward = rewardRepository.saveAndFlush(reward);

        UUID outgoingEventId = UUID.randomUUID();

        RewardCalculatedEvent outgoingEvent = new RewardCalculatedEvent(
            outgoingEventId,
            "RewardCalculated",
            1,
            savedReward.getId(),
            savedReward.getRewardReference(),
            savedReward.getTransactionId(),
            savedReward.getCustomerId(),
            savedReward.getTransactionAmount(),
            savedReward.getCurrency(),
            savedReward.getPointsEarned(),
            savedReward.getRewardStatus().name(),
            OffsetDateTime.now()
        );

        try {
            String payload = objectMapper.writeValueAsString(outgoingEvent);

            RewardOutboxEvent outboxEvent = new RewardOutboxEvent(
                outgoingEventId,
                "Reward",
                savedReward.getId(),
                "RewardCalculated",
                1,
                rewardCalculatedTopic,
                payload
            );

            rewardOutboxRepository.save(outboxEvent);

        } catch (JacksonException exception) {
            throw new IllegalStateException(
                "Failed to serialize RewardCalculated event",
                exception
            );
        }
    }

    private void validate(TransactionApprovedEvent event) {

        if (event == null
            || event.eventId() == null
            || !"TransactionApproved".equals(event.eventType())
            || event.eventVersion() != 1
            || event.transactionId() == null
            || event.customerId() == null
            || event.transactionAmount() == null
            || event.transactionAmount().compareTo(BigDecimal.ZERO) <= 0
            || event.currency() == null
            || !event.currency().matches("[A-Z]{3}")
            || event.cardNetwork() == null
            || event.cardNetwork().isBlank()
            || event.occurredAt() == null) {

            throw new IllegalArgumentException(
                "Invalid TransactionApproved event"
            );
        }
    }
}
