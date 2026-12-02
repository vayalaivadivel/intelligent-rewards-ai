package com.vayalai.rewards.reward.repository;

import com.vayalai.rewards.reward.entity.Reward;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import org.springframework.data.jpa.repository.JpaRepository;

public interface RewardRepository extends JpaRepository<Reward, UUID> {

    Optional<Reward> findByTransactionId(UUID transactionId);

    List<Reward> findAllByCustomerIdOrderByCreatedAtDesc(UUID customerId);

    boolean existsByTransactionId(UUID transactionId);
}
