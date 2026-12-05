package com.vayalai.rewards.transaction.exception;

public class CustomerNotEligibleException extends RuntimeException {

    public CustomerNotEligibleException(String message) {
        super(message);
    }
}