package com.vayalai.rewards.transaction.controller;

import com.vayalai.rewards.transaction.dto.CreateTransactionRequest;
import com.vayalai.rewards.transaction.dto.TransactionResponse;
import com.vayalai.rewards.transaction.service.CardTransactionService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.UUID;

@RestController
@RequestMapping("/api/v1/transactions")
public class CardTransactionController {

    private final CardTransactionService service;

    public CardTransactionController(CardTransactionService service) {
        this.service = service;
    }

    @PostMapping
    public ResponseEntity<TransactionResponse> createTransaction(
            @Valid @RequestBody CreateTransactionRequest request) {

        TransactionResponse response = service.createTransaction(request);

        return ResponseEntity.status(HttpStatus.CREATED).body(response);
    }

    @GetMapping("/{id}")
    public ResponseEntity<TransactionResponse> getTransaction(@PathVariable UUID id) {
        return ResponseEntity.ok(service.getTransaction(id));
    }

    @GetMapping("/reference/{reference}")
    public ResponseEntity<TransactionResponse> getByReference(
            @PathVariable String reference) {

        return ResponseEntity.ok(service.getByReference(reference));
    }
}
