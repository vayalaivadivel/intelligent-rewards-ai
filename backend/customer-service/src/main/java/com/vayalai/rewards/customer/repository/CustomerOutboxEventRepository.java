package com.vayalai.rewards.customer.repository;

import com.vayalai.rewards.customer.entity.CustomerOutboxEvent;
import com.vayalai.rewards.customer.entity.OutboxStatus;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.UUID;

public interface CustomerOutboxEventRepository
        extends JpaRepository<CustomerOutboxEvent, UUID> {

    List<CustomerOutboxEvent> findTop100ByStatusOrderByCreatedAtAsc(
            OutboxStatus status
    );
}