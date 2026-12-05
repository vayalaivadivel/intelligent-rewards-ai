package com.vayalai.rewards.reward.entity;

import jakarta.persistence.*;
import java.time.OffsetDateTime;
import java.util.UUID;

@Entity
@Table(name = "reward_outbox")
public class RewardOutboxEvent {

    @Id
    private UUID id;

    @Column(name = "aggregate_type", nullable = false, length = 100)
    private String aggregateType;

    @Column(name = "aggregate_id", nullable = false)
    private UUID aggregateId;

    @Column(name = "event_type", nullable = false, length = 100)
    private String eventType;

    @Column(name = "event_version", nullable = false)
    private Integer eventVersion;

    @Column(name = "topic", nullable = false, length = 255)
    private String topic;

    @Column(name = "payload", nullable = false, length = 100000)
    private String payload;

    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false, length = 20)
    private RewardOutboxStatus status;

    @Column(name = "attempts", nullable = false)
    private Integer attempts;

    @Column(name = "created_at", nullable = false, updatable = false)
    private OffsetDateTime createdAt;

    @Column(name = "published_at")
    private OffsetDateTime publishedAt;

    @Column(name = "last_error", length = 10000)
    private String lastError;

    @Column(name = "locked_until")
    private OffsetDateTime lockedUntil;

    @Column(name = "next_attempt_at", nullable = false)
    private OffsetDateTime nextAttemptAt;

    protected RewardOutboxEvent() {
    }

    public RewardOutboxEvent(
        UUID id,
        String aggregateType,
        UUID aggregateId,
        String eventType,
        Integer eventVersion,
        String topic,
        String payload
    ) {
        this.id = id;
        this.aggregateType = aggregateType;
        this.aggregateId = aggregateId;
        this.eventType = eventType;
        this.eventVersion = eventVersion;
        this.topic = topic;
        this.payload = payload;
        this.status = RewardOutboxStatus.PENDING;
        this.attempts = 0;
        this.createdAt = OffsetDateTime.now();
        this.nextAttemptAt = this.createdAt;
    }

    public void markProcessing(OffsetDateTime leaseUntil) {
        this.status = RewardOutboxStatus.PROCESSING;
        this.lockedUntil = leaseUntil;
    }

    public void markPublished() {
        this.status = RewardOutboxStatus.PUBLISHED;
        this.publishedAt = OffsetDateTime.now();
        this.lockedUntil = null;
        this.lastError = null;
    }

    public void recordFailure(String error, int maxAttempts) {
        this.attempts++;

        if (error != null && error.length() > 10000) {
            error = error.substring(0, 10000);
        }

        this.lastError = error;
        this.lockedUntil = null;

        if (this.attempts >= maxAttempts) {
            this.status = RewardOutboxStatus.FAILED;
            return;
        }

        this.status = RewardOutboxStatus.PENDING;

        long delaySeconds = Math.min(
            60L * (1L << Math.min(this.attempts - 1, 6)),
            3600L
        );

        this.nextAttemptAt = OffsetDateTime.now()
            .plusSeconds(delaySeconds);
    }

    public UUID getId() { return id; }
    public String getAggregateType() { return aggregateType; }
    public UUID getAggregateId() { return aggregateId; }
    public String getEventType() { return eventType; }
    public Integer getEventVersion() { return eventVersion; }
    public String getTopic() { return topic; }
    public String getPayload() { return payload; }
    public RewardOutboxStatus getStatus() { return status; }
    public Integer getAttempts() { return attempts; }
    public OffsetDateTime getCreatedAt() { return createdAt; }
    public OffsetDateTime getPublishedAt() { return publishedAt; }
    public String getLastError() { return lastError; }
    public OffsetDateTime getLockedUntil() { return lockedUntil; }
    public OffsetDateTime getNextAttemptAt() { return nextAttemptAt; }
}
