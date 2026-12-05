package com.vayalai.rewards.transaction.config;

import java.util.Map;
import java.util.concurrent.TimeUnit;

import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.clients.admin.AdminClientConfig;
import org.apache.kafka.common.Node;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.health.contributor.Health;
import org.springframework.boot.health.contributor.HealthIndicator;
import org.springframework.stereotype.Component;

@Component("kafka")
public class KafkaHealthIndicator implements HealthIndicator {

    private final String bootstrapServers;

    public KafkaHealthIndicator(
        @Value("${spring.kafka.bootstrap-servers:localhost:9092}")
        String bootstrapServers
    ) {
        this.bootstrapServers = bootstrapServers;
    }

    @Override
    public Health health() {

        Map<String, Object> properties = Map.of(
            AdminClientConfig.BOOTSTRAP_SERVERS_CONFIG,
            bootstrapServers
        );

        try (AdminClient adminClient = AdminClient.create(properties)) {

            var brokers = adminClient.describeCluster()
                .nodes()
                .get(3, TimeUnit.SECONDS);

            return Health.up()
                .withDetail("bootstrapServers", bootstrapServers)
                .withDetail("brokerCount", brokers.size())
                .withDetail(
                    "brokers",
                    brokers.stream()
                        .map(node -> node.host() + ":" + node.port())
                        .toList()
                )
                .build();

        } catch (Exception exception) {
            return Health.down()
                .withDetail("bootstrapServers", bootstrapServers)
                .withDetail("error", exception.getMessage())
                .build();
        }
    }
}
