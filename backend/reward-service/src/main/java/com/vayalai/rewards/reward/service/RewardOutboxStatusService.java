package com.vayalai.rewards.reward.service;

import com.vayalai.rewards.reward.entity.RewardOutboxEvent;
import com.vayalai.rewards.reward.repository.RewardOutboxRepository;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class RewardOutboxStatusService {

    private final RewardOutboxRepository repository;
    private final int maxAttempts;

    public RewardOutboxStatusService(
        RewardOutboxRepository repository,
        @Value("${app.outbox.max-attempts:5}") int maxAttempts
    ) {
        this.repository = repository;
        this.maxAttempts = maxAttempts;
    }

    @Transactional
    public void markPublished(UUID eventId) {
        RewardOutboxEvent event = repository.findById(eventId)
            .orElseThrow(() ->
                new IllegalStateException(
                    "Reward outbox event not found: " + eventId));

        event.markPublished();
    }

    @Transactional
    public void recordFailure(UUID eventId, String error) {
        RewardOutboxEvent event = repository.findById(eventId)
            .orElseThrow(() ->
                new IllegalStateException(
                    "Reward outbox event not found: " + eventId));

        event.recordFailure(error, maxAttempts);
    }
}
