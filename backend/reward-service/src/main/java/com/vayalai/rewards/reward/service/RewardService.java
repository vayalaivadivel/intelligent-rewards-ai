package com.vayalai.rewards.reward.service;

import com.vayalai.rewards.reward.dto.CalculateRewardRequest;
import com.vayalai.rewards.reward.dto.RewardResponse;
import com.vayalai.rewards.reward.entity.Reward;
import com.vayalai.rewards.reward.entity.RewardStatus;
import com.vayalai.rewards.reward.exception.DuplicateRewardException;
import com.vayalai.rewards.reward.exception.RewardNotFoundException;
import com.vayalai.rewards.reward.repository.RewardRepository;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.List;
import java.util.UUID;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class RewardService {

    private static final BigDecimal AMOUNT_PER_POINT = new BigDecimal("100");

    private final RewardRepository rewardRepository;

    public RewardService(RewardRepository rewardRepository) {
        this.rewardRepository = rewardRepository;
    }

    @Transactional
    public RewardResponse calculateReward(CalculateRewardRequest request) {

        if (rewardRepository.existsByTransactionId(request.transactionId())) {
            throw new DuplicateRewardException(
                "A reward already exists for transaction: " + request.transactionId()
            );
        }

        int points = request.transactionAmount()
            .divide(AMOUNT_PER_POINT, 0, RoundingMode.DOWN)
            .intValueExact();

        Reward reward = new Reward();
        reward.setRewardReference("RWD-" + UUID.randomUUID()
            .toString().replace("-", "").substring(0, 12).toUpperCase());
        reward.setTransactionId(request.transactionId());
        reward.setCustomerId(request.customerId());
        reward.setTransactionAmount(request.transactionAmount());
        reward.setCurrency(request.currency());
        reward.setPointsEarned(points);
        reward.setRewardStatus(RewardStatus.CALCULATED);

        try {
            return toResponse(rewardRepository.saveAndFlush(reward));
        } catch (DataIntegrityViolationException exception) {
            throw new DuplicateRewardException(
                "A reward already exists for transaction: " + request.transactionId()
            );
        }
    }

    @Transactional(readOnly = true)
    public RewardResponse getReward(UUID id) {
        return rewardRepository.findById(id)
            .map(this::toResponse)
            .orElseThrow(() ->
                new RewardNotFoundException("Reward not found: " + id));
    }

    @Transactional(readOnly = true)
    public RewardResponse getRewardByTransaction(UUID transactionId) {
        return rewardRepository.findByTransactionId(transactionId)
            .map(this::toResponse)
            .orElseThrow(() ->
                new RewardNotFoundException(
                    "Reward not found for transaction: " + transactionId));
    }

    @Transactional(readOnly = true)
    public List<RewardResponse> getRewardsByCustomer(UUID customerId) {
        return rewardRepository.findAllByCustomerIdOrderByCreatedAtDesc(customerId)
            .stream()
            .map(this::toResponse)
            .toList();
    }

    private RewardResponse toResponse(Reward reward) {
        return new RewardResponse(
            reward.getId(),
            reward.getRewardReference(),
            reward.getTransactionId(),
            reward.getCustomerId(),
            reward.getTransactionAmount(),
            reward.getCurrency(),
            reward.getPointsEarned(),
            reward.getRewardStatus(),
            reward.getCreatedAt(),
            reward.getUpdatedAt()
        );
    }
}
