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
import com.audit.cockpit.entity.ReportRecord;
import com.audit.cockpit.entity.ReportTemplate;
import com.audit.cockpit.service.ReportRecordService;
import com.audit.cockpit.service.ReportTemplateService;

@RestController
@RequestMapping("/api/report")
public class ReportController {
    private final ReportTemplateService templateService;
    private final ReportRecordService recordService;

    public ReportController(ReportTemplateService templateService, ReportRecordService recordService) {
        this.templateService = templateService;
        this.recordService = recordService;
    }

    @GetMapping("/templates")
    public Result<List<ReportTemplate>> listTemplates() {
        return Result.ok(templateService.list());
    }

    @PostMapping("/templates")
    public Result<ReportTemplate> saveTemplate(@RequestBody ReportTemplate template) {
        templateService.saveOrUpdate(template);
        return Result.ok(template);
    }

    @DeleteMapping("/templates/{id}")
    public Result<Boolean> deleteTemplate(@PathVariable Long id) {
        return Result.ok(templateService.removeById(id));
    }

    @GetMapping("/records")
    public Result<List<ReportRecord>> listRecords() {
        return Result.ok(recordService.list());
    }
}
