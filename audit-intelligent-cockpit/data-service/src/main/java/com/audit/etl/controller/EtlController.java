package com.audit.etl.controller;

import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.audit.etl.model.EtlJob;
import com.audit.etl.service.EtlStatusService;

@RestController
@RequestMapping("/api/etl")
public class EtlController {
    private final EtlStatusService statusService;

    public EtlController(EtlStatusService statusService) {
        this.statusService = statusService;
    }

    @GetMapping("/status")
    public Map<String, Object> status() {
        return Map.of("success", true, "data", statusService.getStatus());
    }

    @GetMapping("/jobs")
    public Map<String, Object> jobs() {
        return Map.of("success", true, "data", Map.of("items", statusService.listJobs()));
    }

    @PostMapping("/run")
    public Map<String, Object> run(@RequestParam(required = false) String jobId) {
        EtlJob job = statusService.triggerJob(jobId);
        return Map.of("success", true, "data", Map.of("status", "queued", "jobId", job != null ? job.getId() : ""));
    }

    @PostMapping("/jobs/{jobId}/run")
    public Map<String, Object> runJob(@PathVariable String jobId) {
        EtlJob job = statusService.triggerJob(jobId);
        return Map.of("success", true, "data", Map.of("status", "queued", "jobId", job != null ? job.getId() : ""));
    }
}
