package com.vayalai.rewards.transaction.service;

import com.vayalai.rewards.transaction.dto.CreateTransactionRequest;
import com.vayalai.rewards.transaction.dto.TransactionResponse;
import com.vayalai.rewards.transaction.entity.CardTransaction;
import com.vayalai.rewards.transaction.entity.RewardStatus;
import com.vayalai.rewards.transaction.exception.DuplicateTransactionException;
import com.vayalai.rewards.transaction.exception.TransactionNotFoundException;
import com.vayalai.rewards.transaction.repository.CardTransactionRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.UUID;

@Service
public class CardTransactionService {

    private final CardTransactionRepository repository;

    public CardTransactionService(CardTransactionRepository repository) {
        this.repository = repository;
    }

    @Transactional
    public TransactionResponse createTransaction(CreateTransactionRequest request) {

        if (repository.existsByTransactionReference(request.transactionReference())) {
            throw new DuplicateTransactionException(
                    "Transaction reference already exists: " + request.transactionReference()
            );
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

        return toResponse(repository.save(transaction));
    }

    @Transactional(readOnly = true)
    public TransactionResponse getTransaction(UUID id) {
        CardTransaction transaction = repository.findById(id)
                .orElseThrow(() -> new TransactionNotFoundException(
                        "Transaction not found: " + id
                ));

        return toResponse(transaction);
    }

    @Transactional(readOnly = true)
    public TransactionResponse getByReference(String reference) {
        CardTransaction transaction = repository.findByTransactionReference(reference)
                .orElseThrow(() -> new TransactionNotFoundException(
                        "Transaction not found for reference: " + reference
                ));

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