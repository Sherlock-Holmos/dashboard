package com.audit.cockpit.controller;

import java.util.List;

import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.audit.cockpit.dto.response.Result;
import com.audit.cockpit.entity.AuditData;
import com.audit.cockpit.service.AuditDataService;

@RestController
@RequestMapping("/api/audit")
public class AuditDataController {
    private final AuditDataService auditDataService;

    public AuditDataController(AuditDataService auditDataService) {
        this.auditDataService = auditDataService;
    }

    @GetMapping
    public Result<List<AuditData>> list() {
        return Result.ok(auditDataService.list());
    }

    @PostMapping
    public Result<AuditData> save(@RequestBody AuditData auditData) {
        auditDataService.saveOrUpdate(auditData);
        return Result.ok(auditData);
    }

    @DeleteMapping("/{id}")
    public Result<Boolean> delete(@PathVariable Long id) {
        return Result.ok(auditDataService.removeById(id));
    }
}
