package com.vayalai.rewards.customer.dto;

import java.time.OffsetDateTime;
import java.util.UUID;

public record CustomerStatusChangedEvent(
        UUID eventId,
        String eventType,
        int eventVersion,
        UUID customerId,
        String oldStatus,
        String newStatus,
        OffsetDateTime occurredAt
) {
}