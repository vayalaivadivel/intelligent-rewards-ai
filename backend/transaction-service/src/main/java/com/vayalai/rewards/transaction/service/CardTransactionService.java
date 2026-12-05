package com.vayalai.rewards.transaction.service;

import com.vayalai.rewards.transaction.dto.CreateTransactionRequest;
import com.vayalai.rewards.transaction.dto.TransactionApprovedEvent;
import com.vayalai.rewards.transaction.dto.TransactionResponse;
import com.vayalai.rewards.transaction.entity.CardTransaction;
import com.vayalai.rewards.transaction.entity.Customer;
import com.vayalai.rewards.transaction.entity.CustomerStatus;
import com.vayalai.rewards.transaction.entity.OutboxEvent;
import com.vayalai.rewards.transaction.entity.RewardStatus;
import com.vayalai.rewards.transaction.entity.TransactionStatus;
import com.vayalai.rewards.transaction.exception.CustomerNotEligibleException;
import com.vayalai.rewards.transaction.exception.DuplicateTransactionException;
import com.vayalai.rewards.transaction.exception.TransactionNotFoundException;
import com.vayalai.rewards.transaction.repository.CardTransactionRepository;
import com.vayalai.rewards.transaction.repository.CustomerRepository;
import com.vayalai.rewards.transaction.repository.OutboxEventRepository;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.ObjectMapper;

import java.util.UUID;

@Service
public class CardTransactionService {

    private final CardTransactionRepository repository;
    private final CustomerRepository customerRepository;
    private final OutboxEventRepository outboxEventRepository;
    private final ObjectMapper objectMapper;
    private final String transactionApprovedTopic;

    public CardTransactionService(
            CardTransactionRepository repository,
            CustomerRepository customerRepository,
            OutboxEventRepository outboxEventRepository,
            ObjectMapper objectMapper,
            @Value("${app.kafka.topics.transaction-approved}")
            String transactionApprovedTopic) {

        this.repository = repository;
        this.customerRepository = customerRepository;
        this.outboxEventRepository = outboxEventRepository;
        this.objectMapper = objectMapper;
        this.transactionApprovedTopic = transactionApprovedTopic;
    }

    @Transactional
    public TransactionResponse createTransaction(CreateTransactionRequest request) {

        if (repository.existsByTransactionReference(request.transactionReference())) {
            throw new DuplicateTransactionException(
                    "Transaction reference already exists: "
                            + request.transactionReference());
        }

        Customer customer = customerRepository.findById(request.customerId())
                .orElseThrow(() -> new CustomerNotEligibleException(
                        "Customer is not registered in Transaction Service: "
                                + request.customerId()));

        if (customer.getCustomerStatus() != CustomerStatus.ACTIVE) {
            throw new CustomerNotEligibleException(
                    "Customer is not eligible to perform transactions. Status: "
                            + customer.getCustomerStatus());
        }

        CardTransaction transaction = new CardTransaction(
                request.transactionReference(),
                request.customerId(),
                request.cardNetwork(),
                request.merchantId(),
                request.merchantName(),
                request.transactionAmount(),
                request.currency(),
                request.transactionStatus(),
                RewardStatus.PENDING,
                request.transactionTimestamp()
        );

        CardTransaction savedTransaction = repository.save(transaction);

        if (savedTransaction.getTransactionStatus() == TransactionStatus.APPROVED) {
            createOutboxEvent(savedTransaction);
        }

        return toResponse(savedTransaction);
    }

    private void createOutboxEvent(CardTransaction transaction) {

        UUID eventId = UUID.randomUUID();

        TransactionApprovedEvent event = new TransactionApprovedEvent(
                eventId,
                "TransactionApproved",
                1,
                transaction.getId(),
                transaction.getTransactionReference(),
                transaction.getCustomerId(),
                transaction.getTransactionAmount(),
                transaction.getCurrency(),
                transaction.getCardNetwork(),
                transaction.getTransactionTimestamp()
        );

        try {
            String payload = objectMapper.writeValueAsString(event);

            OutboxEvent outboxEvent = new OutboxEvent(
                    eventId,
                    "CardTransaction",
                    transaction.getId(),
                    "TransactionApproved",
                    1,
                    transactionApprovedTopic,
                    payload
            );

            outboxEventRepository.save(outboxEvent);

        } catch (JacksonException exception) {
            throw new IllegalStateException(
                    "Failed to serialize TransactionApproved event",
                    exception
            );
        }
    }

    @Transactional(readOnly = true)
    public TransactionResponse getTransaction(UUID id) {

        CardTransaction transaction = repository.findById(id)
                .orElseThrow(() -> new TransactionNotFoundException(
                        "Transaction not found: " + id));

        return toResponse(transaction);
    }

    @Transactional(readOnly = true)
    public TransactionResponse getByReference(String reference) {

        CardTransaction transaction = repository.findByTransactionReference(reference)
                .orElseThrow(() -> new TransactionNotFoundException(
                        "Transaction not found for reference: " + reference));

        return toResponse(transaction);
    }

    private TransactionResponse toResponse(CardTransaction transaction) {

        return new TransactionResponse(
                transaction.getId(),
                transaction.getTransactionReference(),
                transaction.getCustomerId(),
                transaction.getCardNetwork(),
                transaction.getMerchantId(),
                transaction.getMerchantName(),
                transaction.getTransactionAmount(),
                transaction.getCurrency(),
                transaction.getTransactionStatus(),
                transaction.getRewardStatus(),
                transaction.getTransactionTimestamp(),
                transaction.getCreatedAt()
        );
    }
}