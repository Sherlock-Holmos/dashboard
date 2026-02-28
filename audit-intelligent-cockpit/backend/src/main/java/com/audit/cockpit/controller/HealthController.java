package com.audit.cockpit.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.audit.cockpit.dto.response.Result;

@RestController
@RequestMapping("/api/health")
public class HealthController {
    @GetMapping
    public Result<String> health() {
        return Result.ok("ok");
    }
}
