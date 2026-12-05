package com.vayalai.rewards.customer.publisher;

import com.vayalai.rewards.customer.entity.CustomerOutboxEvent;
import com.vayalai.rewards.customer.entity.OutboxStatus;
import com.vayalai.rewards.customer.repository.CustomerOutboxEventRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.concurrent.TimeUnit;

@Component
public class CustomerOutboxPublisher {

    private static final Logger log =
            LoggerFactory.getLogger(CustomerOutboxPublisher.class);

    private final CustomerOutboxEventRepository outboxRepository;
    private final KafkaTemplate<String, String> kafkaTemplate;
    private final int maxAttempts;

    public CustomerOutboxPublisher(
            CustomerOutboxEventRepository outboxRepository,
            KafkaTemplate<String, String> kafkaTemplate,
            @Value("${app.outbox.max-attempts:3}") int maxAttempts) {

        this.outboxRepository = outboxRepository;
        this.kafkaTemplate = kafkaTemplate;
        this.maxAttempts = maxAttempts;
    }

    @Scheduled(fixedDelayString = "${app.outbox.polling-interval-ms:5000}")
    public void publishPendingEvents() {

        List<CustomerOutboxEvent> events =
                outboxRepository.findTop100ByStatusOrderByCreatedAtAsc(
                        OutboxStatus.PENDING);

        for (CustomerOutboxEvent event : events) {
            try {
                kafkaTemplate.send(
                        event.getTopic(),
                        event.getEventId().toString(),
                        event.getPayload()
                ).get(10, TimeUnit.SECONDS);

                event.markPublished();
                outboxRepository.save(event);

                log.info(
                        "Customer outbox event published successfully. eventId={}, topic={}",
                        event.getEventId(),
                        event.getTopic()
                );

            } catch (Exception exception) {

                if (exception instanceof InterruptedException) {
                    Thread.currentThread().interrupt();
                }

                event.recordFailure(
                        exception.getMessage() != null
                                ? exception.getMessage()
                                : exception.getClass().getSimpleName(),
                        maxAttempts
                );

                outboxRepository.save(event);

                log.error(
                        "Failed to publish customer outbox event. eventId={}, attempts={}, status={}",
                        event.getEventId(),
                        event.getAttempts(),
                        event.getStatus(),
                        exception
                );

                if (Thread.currentThread().isInterrupted()) {
                    return;
                }
            }
        }
    }
}