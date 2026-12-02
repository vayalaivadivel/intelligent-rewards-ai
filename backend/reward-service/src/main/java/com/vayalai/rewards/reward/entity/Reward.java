package com.vayalai.rewards.reward.entity;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.util.UUID;

@Entity
@Table(
    name = "reward",
    uniqueConstraints = {
        @UniqueConstraint(name = "uk_reward_reference", columnNames = "reward_reference"),
        @UniqueConstraint(name = "uk_reward_transaction", columnNames = "transaction_id")
    }
)
public class Reward {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "reward_reference", nullable = false, length = 30)
    private String rewardReference;

    @Column(name = "transaction_id", nullable = false)
    private UUID transactionId;

    @Column(name = "customer_id", nullable = false)
    private UUID customerId;

    @Column(name = "transaction_amount", nullable = false, precision = 19, scale = 2)
    private BigDecimal transactionAmount;

    @Column(name = "currency", nullable = false, length = 3)
    private String currency;

    @Column(name = "points_earned", nullable = false)
    private Integer pointsEarned;

    @Enumerated(EnumType.STRING)
    @Column(name = "reward_status", nullable = false, length = 20)
    private RewardStatus rewardStatus;

    @Column(name = "created_at", nullable = false, updatable = false)
    private OffsetDateTime createdAt;

    @Column(name = "updated_at", nullable = false)
    private OffsetDateTime updatedAt;

    public Reward() {
    }

    @PrePersist
    protected void onCreate() {
        OffsetDateTime now = OffsetDateTime.now();
        createdAt = now;
        updatedAt = now;
        if (rewardStatus == null) {
            rewardStatus = RewardStatus.PENDING;
        }
    }

    @PreUpdate
    protected void onUpdate() {
        updatedAt = OffsetDateTime.now();
    }

    public UUID getId() { return id; }
    public String getRewardReference() { return rewardReference; }
    public void setRewardReference(String value) { this.rewardReference = value; }
    public UUID getTransactionId() { return transactionId; }
    public void setTransactionId(UUID value) { this.transactionId = value; }
    public UUID getCustomerId() { return customerId; }
    public void setCustomerId(UUID value) { this.customerId = value; }
    public BigDecimal getTransactionAmount() { return transactionAmount; }
    public void setTransactionAmount(BigDecimal value) { this.transactionAmount = value; }
    public String getCurrency() { return currency; }
    public void setCurrency(String value) { this.currency = value; }
    public Integer getPointsEarned() { return pointsEarned; }
    public void setPointsEarned(Integer value) { this.pointsEarned = value; }
    public RewardStatus getRewardStatus() { return rewardStatus; }
    public void setRewardStatus(RewardStatus value) { this.rewardStatus = value; }
    public OffsetDateTime getCreatedAt() { return createdAt; }
    public OffsetDateTime getUpdatedAt() { return updatedAt; }
}
