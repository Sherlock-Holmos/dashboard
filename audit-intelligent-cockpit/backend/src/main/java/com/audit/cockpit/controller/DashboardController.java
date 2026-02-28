package com.audit.cockpit.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.audit.cockpit.dto.response.DashboardOverviewDTO;
import com.audit.cockpit.dto.response.DetailResponse;
import com.audit.cockpit.dto.response.ReportResponse;
import com.audit.cockpit.dto.response.Result;
import com.audit.cockpit.service.DashboardService;

@RestController
@RequestMapping("/api/dashboard")
public class DashboardController {
    private final DashboardService dashboardService;

    public DashboardController(DashboardService dashboardService) {
        this.dashboardService = dashboardService;
    }

    @GetMapping("/overview")
    public Result<DashboardOverviewDTO> overview() {
        return Result.ok(dashboardService.getOverview());
    }

    @GetMapping("/refresh")
    public Result<DashboardOverviewDTO> refresh() {
        return Result.ok(dashboardService.refresh());
    }

    @GetMapping("/report")
    public Result<ReportResponse> report() {
        return Result.ok(dashboardService.generateReport());
    }

    @GetMapping("/detail")
    public Result<DetailResponse> detail(@RequestParam String topic) {
        return Result.ok(dashboardService.getDetail(topic));
    }
}
