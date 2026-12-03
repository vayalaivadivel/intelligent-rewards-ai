
package com.vayalai.rewards.transaction;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

import java.util.UUID;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
class TransactionServiceApplicationTests {

    private static final String CUSTOMER_ID =
            "290da5ea-fb67-4648-99a6-fa035dd967cb";

    @Autowired
    private MockMvc mockMvc;

    @Test
    void contextLoads() {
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
}