package com.audit.cockpit.controller;

import java.time.LocalDateTime;
import java.util.Map;

import jakarta.servlet.http.HttpServletRequest;

import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.audit.cockpit.dto.response.Result;
import com.audit.cockpit.entity.OperationLog;
import com.audit.cockpit.entity.User;
import com.audit.cockpit.mapper.OperationLogMapper;
import com.audit.cockpit.mapper.UserMapper;
import com.audit.cockpit.service.DataServiceClient;

@RestController
@RequestMapping("/api/etl")
public class EtlFacadeController {
    private final DataServiceClient dataServiceClient;
    private final OperationLogMapper operationLogMapper;
    private final UserMapper userMapper;

    public EtlFacadeController(
        DataServiceClient dataServiceClient,
        OperationLogMapper operationLogMapper,
        UserMapper userMapper
    ) {
        this.dataServiceClient = dataServiceClient;
        this.operationLogMapper = operationLogMapper;
        this.userMapper = userMapper;
    }

    @GetMapping("/status")
    public Result<Object> status() {
        return Result.ok(dataServiceClient.fetchStatus());
    }

    @GetMapping("/jobs")
    public Result<Map<String, Object>> jobs() {
        return Result.ok(dataServiceClient.fetchJobs());
    }

    @PostMapping("/run")
    public Result<Map<String, Object>> run(
        @RequestParam(required = false) String jobId,
        Authentication authentication,
        HttpServletRequest request
    ) {
        Map<String, Object> result = dataServiceClient.runJob(jobId);
        recordLog(authentication, request, jobId);
        return Result.ok(result);
    }

    @PostMapping("/jobs/{jobId}/run")
    public Result<Map<String, Object>> runJob(
        @PathVariable String jobId,
        Authentication authentication,
        HttpServletRequest request
    ) {
        Map<String, Object> result = dataServiceClient.runJob(jobId);
        recordLog(authentication, request, jobId);
        return Result.ok(result);
    }

    private void recordLog(Authentication authentication, HttpServletRequest request, String jobId) {
        String username = authentication != null ? authentication.getName() : null;
        User user = username != null ? userMapper.findByUsername(username) : null;
        OperationLog log = new OperationLog();
        log.setUserId(user != null ? user.getId() : null);
        log.setAction(jobId == null || jobId.isBlank() ? "触发ETL运行" : "触发ETL作业: " + jobId);
        log.setIp(request.getRemoteAddr());
        log.setCreatedAt(LocalDateTime.now());
        operationLogMapper.insert(log);
    }
}
