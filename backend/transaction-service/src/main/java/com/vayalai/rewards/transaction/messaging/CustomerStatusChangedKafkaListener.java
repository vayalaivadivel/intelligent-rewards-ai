package com.vayalai.rewards.transaction.messaging;

import com.vayalai.rewards.transaction.dto.CustomerStatusChangedEvent;
import com.vayalai.rewards.transaction.entity.CustomerStatus;
import com.vayalai.rewards.transaction.service.CustomerStatusService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

@Component
public class CustomerStatusChangedKafkaListener {

    private static final Logger log =
            LoggerFactory.getLogger(CustomerStatusChangedKafkaListener.class);

    private final ObjectMapper objectMapper;
    private final CustomerStatusService customerStatusService;

    public CustomerStatusChangedKafkaListener(
            ObjectMapper objectMapper,
            CustomerStatusService customerStatusService) {
        this.objectMapper = objectMapper;
        this.customerStatusService = customerStatusService;
    }

    @KafkaListener(
            topics = "${app.kafka.topics.customer-status-changed}",
            groupId = "${spring.kafka.consumer.group-id}"
    )
    public void consume(String message) {

        log.info("Received CustomerStatusChanged event: {}", message);

        try {
            CustomerStatusChangedEvent event =
                    objectMapper.readValue(
                            message,
                            CustomerStatusChangedEvent.class
                    );

            validateEvent(event);

            CustomerStatus newStatus =
                    CustomerStatus.valueOf(event.newStatus());

            customerStatusService.updateCustomerStatus(
                    event.customerId(),
                    newStatus,
                    event.occurredAt()
            );

            log.info(
                    "Successfully processed CustomerStatusChanged event for customer {}: {} -> {}",
                    event.customerId(),
                    event.oldStatus(),
                    event.newStatus()
            );

        } catch (Exception exception) {
            log.error(
                    "Failed to process CustomerStatusChanged event: {}",
                    message,
                    exception
            );

            throw new IllegalStateException(
                    "CustomerStatusChanged event processing failed",
                    exception
            );
        }
    }

    private void validateEvent(CustomerStatusChangedEvent event) {

        if (event == null
                || event.eventId() == null
                || event.customerId() == null
                || event.eventType() == null
                || !"CustomerStatusChanged".equals(event.eventType())
                || event.eventVersion() != 1
                || event.oldStatus() == null
                || event.newStatus() == null
                || event.occurredAt() == null) {

            throw new IllegalArgumentException(
                    "Invalid CustomerStatusChanged event"
            );
        }

        CustomerStatus.valueOf(event.oldStatus());
        CustomerStatus.valueOf(event.newStatus());
    }
}
