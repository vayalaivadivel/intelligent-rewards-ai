package com.vayalai.rewards.reward.service;

import com.vayalai.rewards.reward.entity.RewardOutboxEvent;
import java.util.List;
import java.util.concurrent.CompletionException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
@ConditionalOnProperty(
    name = "app.outbox.enabled",
    havingValue = "true"
)
public class RewardOutboxPublisher {

    private static final Logger log =
        LoggerFactory.getLogger(RewardOutboxPublisher.class);

    private final RewardOutboxClaimService claimService;
    private final RewardOutboxStatusService statusService;
    private final KafkaTemplate<String, String> kafkaTemplate;

    public RewardOutboxPublisher(
        RewardOutboxClaimService claimService,
        RewardOutboxStatusService statusService,
        KafkaTemplate<String, String> kafkaTemplate
    ) {
        this.claimService = claimService;
        this.statusService = statusService;
        this.kafkaTemplate = kafkaTemplate;
    }

    @Scheduled(fixedDelayString = "${app.outbox.poll-interval-ms:5000}")
    public void publishPendingEvents() {

        List<RewardOutboxEvent> events = claimService.claimBatch();

        if (events.isEmpty()) {
            return;
        }

        log.info("Claimed {} reward outbox events", events.size());

        for (RewardOutboxEvent event : events) {
            publishEvent(event);
        }
    }

    private void publishEvent(RewardOutboxEvent event) {

        try {
            kafkaTemplate.send(
                event.getTopic(),
                event.getAggregateId().toString(),
                event.getPayload()
            ).whenComplete((result, exception) -> {

                if (exception == null) {
                    try {
                        statusService.markPublished(event.getId());

                        log.info(
                            "Published reward outbox event: eventId={}, topic={}",
                            event.getId(),
                            event.getTopic()
                        );
                    } catch (RuntimeException statusException) {
                        log.error(
                            "Kafka acknowledged event {}, but outbox status update failed. Lease recovery will retry it.",
                            event.getId(),
                            statusException
                        );
                    }

                } else {
                    try {
                        Throwable cause = exception instanceof CompletionException
                            && exception.getCause() != null
                            ? exception.getCause()
                            : exception;

                        statusService.recordFailure(
                            event.getId(),
                            cause.getMessage()
                        );

                        log.error(
                            "Failed to publish reward outbox event: eventId={}, topic={}",
                            event.getId(),
                            event.getTopic(),
                            cause
                        );
                    } catch (RuntimeException statusException) {
                        log.error(
                            "Failed to record publication failure for event {}. Lease recovery will retry it.",
                            event.getId(),
                            statusException
                        );
                    }
                }
            });

        } catch (RuntimeException exception) {
            try {
                statusService.recordFailure(
                    event.getId(),
                    exception.getMessage()
                );
            } catch (RuntimeException statusException) {
                log.error(
                    "Could not record synchronous publication failure for event {}",
                    event.getId(),
                    statusException
                );
            }

            log.error(
                "Unable to submit reward outbox event: eventId={}",
                event.getId(),
                exception
            );
        }
    }
}
