
package com.vayalai.rewards.transaction.controller;

import com.vayalai.rewards.transaction.dto.CreateTransactionRequest;
import com.vayalai.rewards.transaction.dto.TransactionResponse;
import com.vayalai.rewards.transaction.service.CardTransactionService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.responses.ApiResponses;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.UUID;

@RestController
@RequestMapping("/api/v1/transactions")
@Tag(
        name = "Card Transactions",
        description = "APIs for creating and retrieving card transactions"
)
public class CardTransactionController {

    private final CardTransactionService service;

    public CardTransactionController(CardTransactionService service) {
        this.service = service;
    }

    @PostMapping
    @Operation(
            summary = "Create a card transaction",
            description = "Creates a new card transaction and initializes its reward status as PENDING."
    )
    @ApiResponses({
            @ApiResponse(responseCode = "201", description = "Transaction created successfully"),
            @ApiResponse(responseCode = "400", description = "Invalid transaction request"),
            @ApiResponse(responseCode = "409", description = "Duplicate transaction reference")
    })
    public ResponseEntity<TransactionResponse> createTransaction(
            @Valid @RequestBody CreateTransactionRequest request) {

        TransactionResponse response = service.createTransaction(request);

        return ResponseEntity.status(HttpStatus.CREATED).body(response);
    }

    @GetMapping("/{id}")
    @Operation(
            summary = "Get transaction by ID",
            description = "Retrieves a card transaction using its UUID."
    )
    @ApiResponses({
            @ApiResponse(responseCode = "200", description = "Transaction found"),
            @ApiResponse(responseCode = "404", description = "Transaction not found")
    })
    public ResponseEntity<TransactionResponse> getTransaction(
            @PathVariable UUID id) {

        return ResponseEntity.ok(service.getTransaction(id));
    }

    @GetMapping("/reference/{reference}")
    @Operation(
            summary = "Get transaction by reference",
            description = "Retrieves a card transaction using its unique transaction reference."
    )
    @ApiResponses({
            @ApiResponse(responseCode = "200", description = "Transaction found"),
            @ApiResponse(responseCode = "404", description = "Transaction not found")
    })
    public ResponseEntity<TransactionResponse> getByReference(
            @PathVariable String reference) {

        return ResponseEntity.ok(service.getByReference(reference));
    }
}