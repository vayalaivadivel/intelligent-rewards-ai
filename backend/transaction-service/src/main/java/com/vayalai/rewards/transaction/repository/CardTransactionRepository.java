package com.vayalai.rewards.transaction.repository;

import com.vayalai.rewards.transaction.entity.CardTransaction;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;
import java.util.UUID;

public interface CardTransactionRepository extends JpaRepository<CardTransaction, UUID> {

    Optional<CardTransaction> findByTransactionReference(String transactionReference);

    boolean existsByTransactionReference(String transactionReference);
}
