package com.vayalai.rewards.transaction.entity;

import jakarta.persistence.*;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "card_transaction")
public class CardTransaction {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "transaction_reference", nullable = false, unique = true, length = 64)
    private String transactionReference;

    @Column(name = "customer_id")
    private UUID customerId;

    @Enumerated(EnumType.STRING)
    @Column(name = "card_network", nullable = false, length = 20)
    private CardNetwork cardNetwork;

    @Column(name = "merchant_id", nullable = false, length = 64)
    private String merchantId;

    @Column(name = "merchant_name", nullable = false, length = 150)
    private String merchantName;

    @Column(name = "transaction_amount", nullable = false, precision = 19, scale = 2)
    private BigDecimal transactionAmount;

    @Column(nullable = false, length = 3)
    private String currency;

    @Enumerated(EnumType.STRING)
    @Column(name = "transaction_status", nullable = false, length = 20)
    private TransactionStatus transactionStatus;

    @Enumerated(EnumType.STRING)
    @Column(name = "reward_status", nullable = false, length = 20)
    private RewardStatus rewardStatus;

    @Column(name = "transaction_timestamp", nullable = false)
    private Instant transactionTimestamp;

    @Column(name = "created_at", nullable = false, updatable = false)
    private Instant createdAt;

    protected CardTransaction() {
    }

    public CardTransaction(
            String transactionReference,
            UUID customerId,
            CardNetwork cardNetwork,
            String merchantId,
            String merchantName,
            BigDecimal transactionAmount,
            String currency,
            TransactionStatus transactionStatus,
            RewardStatus rewardStatus,
            Instant transactionTimestamp) {

        this.transactionReference = transactionReference;
        this.customerId = customerId;
        this.cardNetwork = cardNetwork;
        this.merchantId = merchantId;
        this.merchantName = merchantName;
        this.transactionAmount = transactionAmount;
        this.currency = currency;
        this.transactionStatus = transactionStatus;
        this.rewardStatus = rewardStatus;
        this.transactionTimestamp = transactionTimestamp;
        this.createdAt = Instant.now();
    }
    public void updateRewardStatus(RewardStatus rewardStatus) {
        this.rewardStatus = rewardStatus;
    }
    public UUID getId() {
        return id;
    }

    public String getTransactionReference() {
        return transactionReference;
    }

    public UUID getCustomerId() {
        return customerId;
    }

    public CardNetwork getCardNetwork() {
        return cardNetwork;
    }

    public String getMerchantId() {
        return merchantId;
    }

    public String getMerchantName() {
        return merchantName;
    }

    public BigDecimal getTransactionAmount() {
        return transactionAmount;
    }

    public String getCurrency() {
        return currency;
    }

    public TransactionStatus getTransactionStatus() {
        return transactionStatus;
    }

    public RewardStatus getRewardStatus() {
        return rewardStatus;
    }

    public Instant getTransactionTimestamp() {
        return transactionTimestamp;
    }

    public Instant getCreatedAt() {
        return createdAt;
    }
}