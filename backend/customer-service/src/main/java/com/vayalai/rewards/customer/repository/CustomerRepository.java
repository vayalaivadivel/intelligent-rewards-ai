package com.vayalai.rewards.customer.repository;

import com.vayalai.rewards.customer.entity.Customer;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;
import java.util.UUID;

public interface CustomerRepository extends JpaRepository<Customer, UUID> {

    Optional<Customer> findByCustomerReference(String customerReference);

    Optional<Customer> findByEmail(String email);

    Optional<Customer> findByPhoneNumber(String phoneNumber);

    boolean existsByCustomerReference(String customerReference);

    boolean existsByEmail(String email);

    boolean existsByPhoneNumber(String phoneNumber);
}