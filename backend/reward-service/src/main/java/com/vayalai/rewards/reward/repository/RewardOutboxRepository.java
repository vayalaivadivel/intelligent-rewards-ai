package com.vayalai.rewards.reward.repository;

import com.vayalai.rewards.reward.entity.RewardOutboxEvent;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.UUID;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface RewardOutboxRepository
    extends JpaRepository<RewardOutboxEvent, UUID> {

    @Query(value = """
        SELECT *
        FROM reward_outbox
        WHERE (
            (status = 'PENDING' AND next_attempt_at <= :now)
            OR
            (status = 'PROCESSING' AND locked_until <= :now)
        )
        ORDER BY created_at ASC
        LIMIT :batchSize
        FOR UPDATE SKIP LOCKED
        """, nativeQuery = true)
    List<RewardOutboxEvent> findEventsToClaim(
        @Param("now") OffsetDateTime now,
        @Param("batchSize") int batchSize
    );
}
