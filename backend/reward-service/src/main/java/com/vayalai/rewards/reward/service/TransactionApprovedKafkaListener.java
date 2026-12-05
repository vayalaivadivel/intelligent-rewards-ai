package com.vayalai.rewards.reward.service;

import com.vayalai.rewards.reward.dto.TransactionApprovedEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.ObjectMapper;

@Component
public class TransactionApprovedKafkaListener {

    private static final Logger log =
        LoggerFactory.getLogger(TransactionApprovedKafkaListener.class);

    private final ObjectMapper objectMapper;
    private final TransactionApprovedEventProcessor eventProcessor;

    public TransactionApprovedKafkaListener(
        ObjectMapper objectMapper,
        TransactionApprovedEventProcessor eventProcessor
    ) {
        this.objectMapper = objectMapper;
        this.eventProcessor = eventProcessor;
    }

    @KafkaListener(
        topics = "${app.kafka.topics.transaction-approved}",
        groupId = "${spring.kafka.consumer.group-id}"
    )
    public void consume(String message) {

        try {
            TransactionApprovedEvent event =
                objectMapper.readValue(message, TransactionApprovedEvent.class);

            eventProcessor.process(event);

            log.info(
                "Successfully processed TransactionApproved event. "
                    + "Event ID: {}, Transaction ID: {}",
                event.eventId(),
                event.transactionId()
            );

        } catch (JacksonException exception) {
            log.error("Failed to deserialize TransactionApproved event", exception);
            throw new IllegalArgumentException(
                "Invalid TransactionApproved Kafka message",
                exception
            );
        }
    }
}
