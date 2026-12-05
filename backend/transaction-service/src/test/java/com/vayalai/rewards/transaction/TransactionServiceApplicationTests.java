
package com.vayalai.rewards.transaction;

import com.vayalai.rewards.transaction.dto.CreateTransactionRequest;
import com.vayalai.rewards.transaction.entity.*;
import com.vayalai.rewards.transaction.repository.CardTransactionRepository;
import com.vayalai.rewards.transaction.repository.OutboxEventRepository;
import com.vayalai.rewards.transaction.service.CardTransactionService;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentMatchers;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;
import com.vayalai.rewards.transaction.entity.OutboxEvent;
import java.math.BigDecimal;
import java.time.Instant;
import java.util.UUID;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.doThrow;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;
import com.vayalai.rewards.transaction.repository.CustomerRepository;
import org.junit.jupiter.api.BeforeEach;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
class TransactionServiceApplicationTests {

    private static final String CUSTOMER_ID =
            "290da5ea-fb67-4648-99a6-fa035dd967cb";
    @Autowired
    private CardTransactionRepository transactionRepository;

    @MockitoSpyBean
    private OutboxEventRepository outboxEventRepository;

    @Autowired
    private CardTransactionService cardTransactionService;

    @Autowired
    private CustomerRepository customerRepository;

    @Autowired
    private MockMvc mockMvc;

    @Test
    void contextLoads() {
    }

    @BeforeEach
    void setUpActiveCustomer() {
        Customer customer = new Customer(
                UUID.fromString(CUSTOMER_ID),
                CustomerStatus.ACTIVE,
                Instant.now()
        );

        customerRepository.save(customer);
    }

    @Test
    void shouldCreateTransaction() throws Exception {
        String reference = "TXN-" + UUID.randomUUID();

        mockMvc.perform(post("/api/v1/transactions")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(validRequest(reference)))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.id").exists())
                .andExpect(jsonPath("$.transactionReference").value(reference))
                .andExpect(jsonPath("$.customerId").value(CUSTOMER_ID))
                .andExpect(jsonPath("$.cardNetwork").value("MASTERCARD"))
                .andExpect(jsonPath("$.transactionAmount").value(5000.00))
                .andExpect(jsonPath("$.currency").value("INR"))
                .andExpect(jsonPath("$.transactionStatus").value("APPROVED"))
                .andExpect(jsonPath("$.rewardStatus").value("PENDING"));
    }

    @Test
    void shouldRetrieveTransactionById() throws Exception {
        String reference = "TXN-" + UUID.randomUUID();

        MvcResult result = mockMvc.perform(post("/api/v1/transactions")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(validRequest(reference)))
                .andExpect(status().isCreated())
                .andReturn();

        String responseBody = result.getResponse().getContentAsString();
        Matcher matcher = Pattern.compile("\"id\":\"([^\"]+)\"").matcher(responseBody);

        if (!matcher.find()) {
            throw new AssertionError("Transaction ID missing from create response");
        }

        String transactionId = matcher.group(1);

        mockMvc.perform(get("/api/v1/transactions/{id}", transactionId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id").value(transactionId))
                .andExpect(jsonPath("$.transactionReference").value(reference))
                .andExpect(jsonPath("$.customerId").value(CUSTOMER_ID));
    }

    @Test
    void shouldRetrieveTransactionByReference() throws Exception {
        String reference = "TXN-" + UUID.randomUUID();

        mockMvc.perform(post("/api/v1/transactions")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(validRequest(reference)))
                .andExpect(status().isCreated());

        mockMvc.perform(get("/api/v1/transactions/reference/{reference}", reference))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.transactionReference").value(reference))
                .andExpect(jsonPath("$.customerId").value(CUSTOMER_ID));
    }

    @Test
    void shouldRejectDuplicateTransactionReference() throws Exception {
        String reference = "TXN-" + UUID.randomUUID();
        String request = validRequest(reference);

        mockMvc.perform(post("/api/v1/transactions")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(request))
                .andExpect(status().isCreated());

        mockMvc.perform(post("/api/v1/transactions")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(request))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.message").exists());
    }

    @Test
    void shouldRejectInvalidTransactionAmount() throws Exception {
        String reference = "TXN-" + UUID.randomUUID();

        String request = """
                {
                  "transactionReference": "%s",
                  "customerId": "%s",
                  "cardNetwork": "MASTERCARD",
                  "merchantId": "MERCHANT-1001",
                  "merchantName": "Demo Electronics",
                  "transactionAmount": 0.00,
                  "currency": "INR",
                  "transactionStatus": "APPROVED",
                  "transactionTimestamp": "2026-11-30T10:00:00Z"
                }
                """.formatted(reference, CUSTOMER_ID);

        mockMvc.perform(post("/api/v1/transactions")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(request))
                .andExpect(status().isBadRequest());
    }

    @Test
    void shouldRejectMissingCustomerId() throws Exception {
        String reference = "TXN-" + UUID.randomUUID();

        String request = """
                {
                  "transactionReference": "%s",
                  "cardNetwork": "MASTERCARD",
                  "merchantId": "MERCHANT-1001",
                  "merchantName": "Demo Electronics",
                  "transactionAmount": 5000.00,
                  "currency": "INR",
                  "transactionStatus": "APPROVED",
                  "transactionTimestamp": "2026-11-30T10:00:00Z"
                }
                """.formatted(reference);

        mockMvc.perform(post("/api/v1/transactions")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(request))
                .andExpect(status().isBadRequest());
    }

    private String validRequest(String reference) {
        return """
                {
                  "transactionReference": "%s",
                  "customerId": "%s",
                  "cardNetwork": "MASTERCARD",
                  "merchantId": "MERCHANT-1001",
                  "merchantName": "Demo Electronics",
                  "transactionAmount": 5000.00,
                  "currency": "INR",
                  "transactionStatus": "APPROVED",
                  "transactionTimestamp": "2026-11-30T10:00:00Z"
                }
                """.formatted(reference, CUSTOMER_ID);


    }

    @Test
    void shouldCreateOutboxEventForApprovedTransaction() throws Exception {

        String reference = "TXN-" + UUID.randomUUID();

        mockMvc.perform(post("/api/v1/transactions")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(validRequest(reference)))
                .andExpect(status().isCreated());

        CardTransaction transaction = transactionRepository
                .findByTransactionReference(reference)
                .orElseThrow();

        assertEquals("APPROVED", transaction.getTransactionStatus().name());
        assertEquals("PENDING", transaction.getRewardStatus().name());

        OutboxEvent event = outboxEventRepository.findAll()
                .stream()
                .filter(e -> e.getAggregateId().equals(transaction.getId()))
                .findFirst()
                .orElseThrow();

        assertEquals("TransactionApproved", event.getEventType());
        assertEquals(
                "transaction.approved.v1-local",
                event.getTopic()
        );
        assertEquals(OutboxEventStatus.PENDING, event.getStatus());
        assertEquals(0, event.getAttempts());
    }

    @Test
    void shouldNotCreateOutboxEventForDeclinedTransaction() throws Exception {

        String reference = "TXN-" + UUID.randomUUID();

        String request = validRequest(reference)
                .replace("\"APPROVED\"", "\"DECLINED\"");

        mockMvc.perform(post("/api/v1/transactions")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(request))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.transactionStatus").value("DECLINED"));

        CardTransaction transaction = transactionRepository
                .findByTransactionReference(reference)
                .orElseThrow();

        assertEquals("DECLINED", transaction.getTransactionStatus().name());

        long outboxCount = outboxEventRepository.findAll()
                .stream()
                .filter(e -> e.getAggregateId().equals(transaction.getId()))
                .count();

        assertEquals(0, outboxCount);
}

    @Test
    void shouldRollbackTransactionWhenOutboxPersistenceFails() {

        String reference = "TXN-" + UUID.randomUUID();

        CreateTransactionRequest request = new CreateTransactionRequest(
                reference,
                UUID.fromString(CUSTOMER_ID),
                CardNetwork.MASTERCARD,
                "MERCHANT-1001",
                "Demo Electronics",
                new BigDecimal("5000.00"),
                "INR",
                TransactionStatus.APPROVED,
                Instant.parse("2026-12-04T10:00:00Z")
        );

        doThrow(new RuntimeException("Simulated Outbox database failure"))
                .when(outboxEventRepository)
                .save(ArgumentMatchers.any(OutboxEvent.class));

        assertThrows(
                RuntimeException.class,
                () -> cardTransactionService.createTransaction(request)
        );

        assertFalse(
                transactionRepository.existsByTransactionReference(reference),
                "Transaction must be rolled back when Outbox persistence fails"
        );
    }

    @Test
    void shouldRejectTransactionForInactiveCustomer() throws Exception {
        Customer customer = customerRepository.findById(
                UUID.fromString(CUSTOMER_ID)
        ).orElseThrow();

        customer.updateStatus(CustomerStatus.INACTIVE, Instant.now());
        customerRepository.save(customer);

        String reference = "TXN-" + UUID.randomUUID();

        mockMvc.perform(post("/api/v1/transactions")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(validRequest(reference)))
                .andExpect(status().isUnprocessableEntity())
                .andExpect(jsonPath("$.message").exists());

        assertFalse(
                transactionRepository.existsByTransactionReference(reference)
        );
    }

    @Test
    void shouldRejectTransactionForUnknownCustomer() throws Exception {
        String unknownCustomerId = UUID.randomUUID().toString();

        String request = validRequest("TXN-" + UUID.randomUUID())
                .replace(CUSTOMER_ID, unknownCustomerId);

        mockMvc.perform(post("/api/v1/transactions")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(request))
                .andExpect(status().isUnprocessableEntity())
                .andExpect(jsonPath("$.message").exists());
    }

}

