package com.vayalai.rewards.reward.controller;

import com.vayalai.rewards.reward.dto.CalculateRewardRequest;
import com.vayalai.rewards.reward.dto.RewardResponse;
import com.vayalai.rewards.reward.service.RewardService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import java.net.URI;
import java.util.List;
import java.util.UUID;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/rewards")
@Tag(name = "Rewards", description = "Reward calculation and retrieval APIs")
public class RewardController {

    private final RewardService rewardService;

    public RewardController(RewardService rewardService) {
        this.rewardService = rewardService;
    }

    @PostMapping("/calculate")
    @Operation(summary = "Calculate rewards for a transaction")
    public ResponseEntity<RewardResponse> calculateReward(
        @Valid @RequestBody CalculateRewardRequest request) {

        RewardResponse response = rewardService.calculateReward(request);

        return ResponseEntity.created(
            URI.create("/api/v1/rewards/" + response.id())
        ).body(response);
    }

    @GetMapping("/{id}")
    @Operation(summary = "Get reward by ID")
    public ResponseEntity<RewardResponse> getReward(@PathVariable UUID id) {
        return ResponseEntity.ok(rewardService.getReward(id));
    }

    @GetMapping("/transaction/{transactionId}")
    @Operation(summary = "Get reward by transaction ID")
    public ResponseEntity<RewardResponse> getRewardByTransaction(
        @PathVariable UUID transactionId) {
        return ResponseEntity.ok(rewardService.getRewardByTransaction(transactionId));
    }

    @GetMapping("/customer/{customerId}")
    @Operation(summary = "Get reward history for a customer")
    public ResponseEntity<List<RewardResponse>> getRewardsByCustomer(
        @PathVariable UUID customerId) {
        return ResponseEntity.ok(rewardService.getRewardsByCustomer(customerId));
    }
}
