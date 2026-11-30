
package com.vayalai.rewards.transaction.config;

import io.swagger.v3.oas.models.OpenAPI;
import io.swagger.v3.oas.models.info.Info;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class OpenApiConfig {

    @Bean
    public OpenAPI transactionServiceOpenAPI() {
        return new OpenAPI()
                .info(new Info()
                        .title("Intelligent Rewards AI - Transaction Service")
                        .description("""
                                REST API for managing card transactions
                                in the Intelligent Rewards AI platform.

                                Supports transaction creation and retrieval
                                across VISA, MASTERCARD and AMEX networks.
                                """)
                        .version("v1.0.0"));
    }
}
