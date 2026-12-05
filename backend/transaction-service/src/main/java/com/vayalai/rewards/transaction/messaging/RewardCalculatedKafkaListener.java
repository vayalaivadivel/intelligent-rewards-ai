package com.vayalai.rewards.transaction.messaging;

import com.vayalai.rewards.transaction.dto.RewardCalculatedEvent;
import com.vayalai.rewards.transaction.service.RewardStatusUpdateService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

@Component
public class RewardCalculatedKafkaListener {

    private static final Logger log =
            LoggerFactory.getLogger(RewardCalculatedKafkaListener.class);

    private final ObjectMapper objectMapper;
    private final RewardStatusUpdateService rewardStatusUpdateService;

    public RewardCalculatedKafkaListener(
            ObjectMapper objectMapper,
            RewardStatusUpdateService rewardStatusUpdateService) {
        this.objectMapper = objectMapper;
        this.rewardStatusUpdateService = rewardStatusUpdateService;
    }

    @KafkaListener(
            topics = "${app.kafka.topics.reward-calculated}",
            groupId = "${spring.kafka.consumer.group-id}"
    )
    public void consume(String message) {

        log.info("Received RewardCalculated event: {}", message);

        try {
            RewardCalculatedEvent event =
                    objectMapper.readValue(
                            message,
                            RewardCalculatedEvent.class
                    );

            validateEvent(event);

            rewardStatusUpdateService.updateRewardStatus(event);

            log.info(
                    "Successfully processed RewardCalculated event for transaction {}",
                    event.transactionId()
            );

        } catch (Exception exception) {
            log.error(
                    "Failed to process RewardCalculated event: {}",
                    message,
                    exception
            );

            throw new IllegalStateException(
                    "RewardCalculated event processing failed",
                    exception
            );
        }
    }

    private void validateEvent(RewardCalculatedEvent event) {

        if (event == null
                || event.eventId() == null
                || event.transactionId() == null
                || event.rewardStatus() == null
                || event.eventVersion() != 1
                || event.eventType() == null
                || event.eventType().isBlank()) {

            throw new IllegalArgumentException(
                    "Invalid RewardCalculated event"
            );
        }
    }
}