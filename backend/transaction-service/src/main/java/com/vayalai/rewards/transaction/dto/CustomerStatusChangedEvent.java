package com.vayalai.rewards.transaction.dto;

import java.time.Instant;
import java.util.UUID;

public record CustomerStatusChangedEvent(
        UUID eventId,
        String eventType,
        int eventVersion,
        UUID customerId,
        String oldStatus,
        String newStatus,
        Instant occurredAt
) {
}
