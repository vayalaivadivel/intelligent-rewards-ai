package com.vayalai.rewards.reward.config;

import io.swagger.v3.oas.models.OpenAPI;
import io.swagger.v3.oas.models.info.Info;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class OpenApiConfig {

    @Bean
    public OpenAPI rewardServiceOpenAPI() {
        return new OpenAPI()
            .info(new Info()
                .title("Intelligent Rewards AI - Reward Service")
                .description("APIs for calculating and retrieving customer rewards")
                .version("v1.0.0"));
    }
}
