package com.vayalai.rewards.transaction.service;

import com.vayalai.rewards.transaction.repository.OutboxEventRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.UUID;

@Service
public class OutboxEventStatusService {

    private final OutboxEventRepository outboxEventRepository;

    public OutboxEventStatusService(
            OutboxEventRepository outboxEventRepository) {
        this.outboxEventRepository = outboxEventRepository;
    }

    @Transactional
    public void markPublished(UUID eventId) {

        outboxEventRepository.findById(eventId).ifPresent(event -> {
            event.markPublished();
        });
    }

    @Transactional
    public void recordFailure(UUID eventId, String error) {

        outboxEventRepository.findById(eventId).ifPresent(event -> {
            event.recordFailure(error);
        });
    }
}
