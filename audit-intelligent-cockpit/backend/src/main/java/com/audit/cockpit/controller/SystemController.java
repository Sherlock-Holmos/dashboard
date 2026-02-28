package com.audit.cockpit.controller;

import java.util.List;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.audit.cockpit.dto.response.Result;
import com.audit.cockpit.entity.AIConfig;
import com.audit.cockpit.entity.DashboardConfig;
import com.audit.cockpit.entity.SystemConfig;
import com.audit.cockpit.service.AIConfigService;
import com.audit.cockpit.service.DashboardConfigService;
import com.audit.cockpit.service.SystemConfigService;

@RestController
@RequestMapping("/api/system/config/raw")
public class SystemController {
    private final SystemConfigService systemConfigService;
    private final DashboardConfigService dashboardConfigService;
    private final AIConfigService aiConfigService;

    public SystemController(
        SystemConfigService systemConfigService,
        DashboardConfigService dashboardConfigService,
        AIConfigService aiConfigService
    ) {
        this.systemConfigService = systemConfigService;
        this.dashboardConfigService = dashboardConfigService;
        this.aiConfigService = aiConfigService;
    }

    @GetMapping
    public Result<List<SystemConfig>> list() {
        return Result.ok(systemConfigService.list());
    }

    @PostMapping
    public Result<SystemConfig> save(@RequestBody SystemConfig config) {
        systemConfigService.saveOrUpdate(config);
        return Result.ok(config);
    }

    @GetMapping("/dashboard")
    public Result<List<DashboardConfig>> dashboardConfig() {
        return Result.ok(dashboardConfigService.list());
    }

    @PostMapping("/dashboard")
    public Result<DashboardConfig> saveDashboardConfig(@RequestBody DashboardConfig config) {
        dashboardConfigService.saveOrUpdate(config);
        return Result.ok(config);
    }

    @GetMapping("/ai")
    public Result<List<AIConfig>> aiConfig() {
        return Result.ok(aiConfigService.list());
    }

    @PostMapping("/ai")
    public Result<AIConfig> saveAIConfig(@RequestBody AIConfig config) {
        aiConfigService.saveOrUpdate(config);
        return Result.ok(config);
    }
}
