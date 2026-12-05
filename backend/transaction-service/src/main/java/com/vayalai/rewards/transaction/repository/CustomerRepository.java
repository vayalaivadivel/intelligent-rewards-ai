package com.vayalai.rewards.transaction.repository;

import com.vayalai.rewards.transaction.entity.Customer;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.UUID;

public interface CustomerRepository extends JpaRepository<Customer, UUID> {
}
