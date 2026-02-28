package com.audit.cockpit.handler;

import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.beans.factory.annotation.Value;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import com.audit.cockpit.dto.response.Result;
import com.audit.cockpit.exception.BusinessException;

@RestControllerAdvice
public class GlobalExceptionHandler {
    private static final Logger logger = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    @Value("${security.open:false}")
    private boolean securityOpen;

	@ExceptionHandler(BusinessException.class)
	public Result<String> handleBusinessException(BusinessException ex) {
		return Result.fail(ex.getMessage());
	}

	@ExceptionHandler(Exception.class)
	public Result<String> handleException(Exception ex) {
		logger.error("Unhandled server error", ex);
		return Result.fail(securityOpen ? ex.getMessage() : "Internal server error");
	}
}
