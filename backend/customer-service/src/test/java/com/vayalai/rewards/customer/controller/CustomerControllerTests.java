package com.vayalai.rewards.customer.controller;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
class CustomerControllerTests {

    private static final String BASE_URL = "/api/v1/customers";

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private ObjectMapper objectMapper;

    private String uniqueValue() {
        long value = Math.floorMod(
                UUID.randomUUID().getMostSignificantBits(),
                1_000_000_000_000L
        );

        return String.format("%012d", value);
    }

    private String customerJson(String email, String phoneNumber) {
        return """
                {
                    "firstName": "Vadivel",
                    "lastName": "Kumar",
                    "email": "%s",
                    "phoneNumber": "%s",
                    "dateOfBirth": "1980-05-15"
                }
                """.formatted(email, phoneNumber);
    }

    private MvcResult registerCustomer(String email, String phoneNumber)
            throws Exception {

        return mockMvc.perform(post(BASE_URL)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(customerJson(email, phoneNumber)))
                .andExpect(status().isCreated())
                .andReturn();
    }

    @Test
    void shouldRegisterCustomerSuccessfully() throws Exception {

        String suffix = uniqueValue();

        MvcResult result = registerCustomer(
                "customer-" + suffix + "@example.com",
                "+919876" + suffix
        );

        JsonNode response = objectMapper.readTree(
                result.getResponse().getContentAsString()
        );

        assertNotNull(response.get("id"));
        assertNotNull(response.get("customerReference"));
        assertEquals("ACTIVE", response.get("status").asText());

        assertTrue(
                result.getResponse().getHeader("Location")
                        .startsWith(BASE_URL + "/")
        );
    }

    @Test
    void shouldGetCustomerById() throws Exception {

        String suffix = uniqueValue();

        MvcResult created = registerCustomer(
                "customer-" + suffix + "@example.com",
                "+919876" + suffix
        );

        String customerId = objectMapper.readTree(
                created.getResponse().getContentAsString()
        ).get("id").asText();

        mockMvc.perform(get(BASE_URL + "/" + customerId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id").value(customerId))
                .andExpect(jsonPath("$.firstName").value("Vadivel"));
    }

    @Test
    void shouldGetCustomerByReference() throws Exception {

        String suffix = uniqueValue();

        MvcResult created = registerCustomer(
                "customer-" + suffix + "@example.com",
                "+919876" + suffix
        );

        String customerReference = objectMapper.readTree(
                created.getResponse().getContentAsString()
        ).get("customerReference").asText();

        mockMvc.perform(
                        get(BASE_URL + "/reference/" + customerReference)
                )
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.customerReference")
                        .value(customerReference));
    }

    @Test
    void shouldRejectDuplicateEmail() throws Exception {

        String suffix = uniqueValue();
        String email = "duplicate-" + suffix + "@example.com";

        registerCustomer(email, "+919876" + suffix);

        mockMvc.perform(post(BASE_URL)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(customerJson(
                                email.toUpperCase(),
                                "+919877" + suffix
                        )))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.title")
                        .value("Duplicate Customer"));
    }

    @Test
    void shouldRejectDuplicatePhoneNumber() throws Exception {

        String suffix = uniqueValue();
        String phoneNumber = "+919876" + suffix;

        registerCustomer(
                "customer1-" + suffix + "@example.com",
                phoneNumber
        );

        mockMvc.perform(post(BASE_URL)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(customerJson(
                                "customer2-" + suffix + "@example.com",
                                phoneNumber
                        )))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.title")
                        .value("Duplicate Customer"));
    }

    @Test
    void shouldRejectInvalidEmail() throws Exception {

        String suffix = uniqueValue();

        mockMvc.perform(post(BASE_URL)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(customerJson(
                                "invalid-email",
                                "+919876" + suffix
                        )))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.title")
                        .value("Validation Failed"));
    }

    @Test
    void shouldRejectInvalidPhoneNumber() throws Exception {

        String suffix = uniqueValue();

        mockMvc.perform(post(BASE_URL)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(customerJson(
                                "customer-" + suffix + "@example.com",
                                "INVALID-PHONE"
                        )))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.title")
                        .value("Validation Failed"));
    }

    @Test
    void shouldReturnNotFoundForUnknownCustomer() throws Exception {

        mockMvc.perform(get(BASE_URL + "/" + UUID.randomUUID()))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.title")
                        .value("Customer Not Found"));
    }
}
