package com.vayalai.rewards.transaction.service;

import com.vayalai.rewards.transaction.entity.OutboxEvent;
import com.vayalai.rewards.transaction.entity.OutboxEventStatus;
import com.vayalai.rewards.transaction.repository.OutboxEventRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.List;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
@ConditionalOnProperty(
        name = "app.outbox.enabled",
        havingValue = "true",
        matchIfMissing = true
)
@Component
public class OutboxPublisher {

    private static final Logger log =
            LoggerFactory.getLogger(OutboxPublisher.class);

    private final OutboxEventRepository outboxEventRepository;
    private final OutboxEventStatusService statusService;
    private final KafkaTemplate<String, String> kafkaTemplate;

    public OutboxPublisher(
            OutboxEventRepository outboxEventRepository,
            OutboxEventStatusService statusService,
            KafkaTemplate<String, String> kafkaTemplate) {

        this.outboxEventRepository = outboxEventRepository;
        this.statusService = statusService;
        this.kafkaTemplate = kafkaTemplate;
    }

    @Scheduled(fixedDelayString = "${app.outbox.poll-interval-ms:5000}")
    public void publishPendingEvents() {

        List<OutboxEvent> pendingEvents =
                outboxEventRepository.findTop100ByStatusOrderByCreatedAtAsc(
                        OutboxEventStatus.PENDING
                );

        for (OutboxEvent event : pendingEvents) {
            publishEvent(event);
        }
    }

    private void publishEvent(OutboxEvent event) {

        try {
            kafkaTemplate.send(
                    event.getTopic(),
                    event.getAggregateId().toString(),
                    event.getPayload()
            ).whenComplete((result, exception) -> {

                if (exception == null) {
                    statusService.markPublished(event.getId());

                    log.info(
                            "Outbox event published. eventId={}, topic={}",
                            event.getId(),
                            event.getTopic()
                    );
                } else {
                    statusService.recordFailure(
                            event.getId(),
                            exception.getMessage()
                    );

                    log.error(
                            "Outbox event publishing failed. eventId={}, topic={}",
                            event.getId(),
                            event.getTopic(),
                            exception
                    );
                }
            });

        } catch (Exception exception) {
            statusService.recordFailure(
                    event.getId(),
                    exception.getMessage()
            );

            log.error(
                    "Unable to submit outbox event. eventId={}",
                    event.getId(),
                    exception
            );
        }
    }
}
