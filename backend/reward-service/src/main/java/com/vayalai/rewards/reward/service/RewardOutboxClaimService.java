package com.vayalai.rewards.reward.service;

import com.vayalai.rewards.reward.entity.RewardOutboxEvent;
import com.vayalai.rewards.reward.repository.RewardOutboxRepository;
import java.time.OffsetDateTime;
import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class RewardOutboxClaimService {

    private final RewardOutboxRepository repository;
    private final int batchSize;
    private final long leaseSeconds;

    public RewardOutboxClaimService(
        RewardOutboxRepository repository,
        @Value("${app.outbox.batch-size:100}") int batchSize,
        @Value("${app.outbox.lease-seconds:60}") long leaseSeconds
    ) {
        this.repository = repository;
        this.batchSize = batchSize;
        this.leaseSeconds = leaseSeconds;
    }

    @Transactional
    public List<RewardOutboxEvent> claimBatch() {

        OffsetDateTime now = OffsetDateTime.now();

        List<RewardOutboxEvent> events =
            repository.findEventsToClaim(now, batchSize);

        OffsetDateTime leaseUntil = now.plusSeconds(leaseSeconds);

        events.forEach(event -> event.markProcessing(leaseUntil));

        return List.copyOf(events);
    }
}
