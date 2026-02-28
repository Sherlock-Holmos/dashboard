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
import com.audit.cockpit.entity.WarningRecord;
import com.audit.cockpit.entity.WarningRule;
import com.audit.cockpit.service.WarningRecordService;
import com.audit.cockpit.service.WarningRuleService;

@RestController
@RequestMapping("/api/warning")
public class WarningController {
    private final WarningRuleService ruleService;
    private final WarningRecordService recordService;

    public WarningController(WarningRuleService ruleService, WarningRecordService recordService) {
        this.ruleService = ruleService;
        this.recordService = recordService;
    }

    @GetMapping("/rules")
    public Result<List<WarningRule>> listRules() {
        return Result.ok(ruleService.list());
    }

    @PostMapping("/rules")
    public Result<WarningRule> saveRule(@RequestBody WarningRule rule) {
        ruleService.saveOrUpdate(rule);
        return Result.ok(rule);
    }

    @DeleteMapping("/rules/{id}")
    public Result<Boolean> deleteRule(@PathVariable Long id) {
        return Result.ok(ruleService.removeById(id));
    }

    @GetMapping("/records")
    public Result<List<WarningRecord>> listRecords() {
        return Result.ok(recordService.list());
    }
}
