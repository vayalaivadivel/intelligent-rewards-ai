
package com.vayalai.rewards.reward.service;

import com.vayalai.rewards.reward.dto.CalculateRewardRequest;
import com.vayalai.rewards.reward.dto.RewardResponse;
import com.vayalai.rewards.reward.entity.Reward;
import com.vayalai.rewards.reward.entity.RewardStatus;
import com.vayalai.rewards.reward.exception.DuplicateRewardException;
import com.vayalai.rewards.reward.exception.RewardNotFoundException;
import com.vayalai.rewards.reward.repository.RewardRepository;
import java.math.BigDecimal;
import java.util.Optional;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class RewardServiceTests {

    @Mock
    private RewardRepository rewardRepository;

    private RewardService rewardService;

    @BeforeEach
    void setUp() {
        rewardService = new RewardService(rewardRepository);
    }

    @Test
    void calculateRewardSuccessfully() {
        UUID transactionId = UUID.randomUUID();
        UUID customerId = UUID.randomUUID();

        CalculateRewardRequest request = new CalculateRewardRequest(
                transactionId, customerId, new BigDecimal("550.00"), "INR");

        when(rewardRepository.existsByTransactionId(transactionId)).thenReturn(false);
        when(rewardRepository.saveAndFlush(any(Reward.class))).thenAnswer(invocation -> {
            Reward reward = invocation.getArgument(0);
            return reward;
        });

        RewardResponse response = rewardService.calculateReward(request);

        assertEquals(5, response.pointsEarned());
        assertEquals("INR", response.currency());
        assertEquals(RewardStatus.CALCULATED, response.rewardStatus());
        assertEquals(transactionId, response.transactionId());
        assertEquals(customerId, response.customerId());
    }

    @Test
    void calculateRewardRoundsDownToWholePoints() {
        UUID transactionId = UUID.randomUUID();

        CalculateRewardRequest request = new CalculateRewardRequest(
                transactionId, UUID.randomUUID(), new BigDecimal("199.99"), "INR");

        when(rewardRepository.existsByTransactionId(transactionId)).thenReturn(false);
        when(rewardRepository.saveAndFlush(any(Reward.class))).thenAnswer(invocation ->
                invocation.getArgument(0));

        RewardResponse response = rewardService.calculateReward(request);

        assertEquals(1, response.pointsEarned());
    }

    @Test
    void duplicateTransactionShouldBeRejected() {
        UUID transactionId = UUID.randomUUID();

        CalculateRewardRequest request = new CalculateRewardRequest(
                transactionId, UUID.randomUUID(), new BigDecimal("500.00"), "INR");

        when(rewardRepository.existsByTransactionId(transactionId)).thenReturn(true);

        assertThrows(DuplicateRewardException.class,
                () -> rewardService.calculateReward(request));

        verify(rewardRepository, never()).saveAndFlush(any());
    }

    @Test
    void getRewardShouldReturnReward() {
        UUID id = UUID.randomUUID();
        Reward reward = createReward();

        when(rewardRepository.findById(id)).thenReturn(Optional.of(reward));

        RewardResponse response = rewardService.getReward(id);

        assertEquals(10, response.pointsEarned());
        assertEquals(RewardStatus.CALCULATED, response.rewardStatus());
    }

    @Test
    void getRewardShouldThrowWhenNotFound() {
        UUID id = UUID.randomUUID();

        when(rewardRepository.findById(id)).thenReturn(Optional.empty());

        assertThrows(RewardNotFoundException.class,
                () -> rewardService.getReward(id));
    }

    private Reward createReward() {
        Reward reward = new Reward();
        reward.setRewardReference("RWD-TEST123456");
        reward.setTransactionId(UUID.randomUUID());
        reward.setCustomerId(UUID.randomUUID());
        reward.setTransactionAmount(new BigDecimal("1000.00"));
        reward.setCurrency("INR");
        reward.setPointsEarned(10);
        reward.setRewardStatus(RewardStatus.CALCULATED);
        return reward;
    }
}
