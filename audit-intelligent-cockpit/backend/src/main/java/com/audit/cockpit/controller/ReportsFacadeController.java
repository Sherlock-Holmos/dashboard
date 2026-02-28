package com.audit.cockpit.controller;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.audit.cockpit.dto.response.Result;
import com.audit.cockpit.entity.ReportRecord;
import com.audit.cockpit.entity.ReportTemplate;
import com.audit.cockpit.mapper.ReportRecordMapper;
import com.audit.cockpit.mapper.ReportTemplateMapper;

@RestController
@RequestMapping("/api/reports")
public class ReportsFacadeController {
    private static final DateTimeFormatter DATETIME = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
    private final ReportTemplateMapper templateMapper;
    private final ReportRecordMapper recordMapper;

    public ReportsFacadeController(ReportTemplateMapper templateMapper, ReportRecordMapper recordMapper) {
        this.templateMapper = templateMapper;
        this.recordMapper = recordMapper;
    }

    @GetMapping("/list")
    public Result<Map<String, Object>> list() {
        List<ReportRecord> records = recordMapper.selectList(new QueryWrapper<ReportRecord>().orderByDesc("created_at"));
        Map<Long, ReportTemplate> templateMap = templateMapper.selectList(null).stream().collect(
            java.util.stream.Collectors.toMap(ReportTemplate::getId, item -> item, (a, b) -> a)
        );
        LocalDate today = LocalDate.now();
        List<Map<String, Object>> items = records.stream().map(record -> {
            ReportTemplate template = templateMap.get(record.getTemplateId());
            String name = template != null ? template.getName() : "整改报告";
            Map<String, Object> row = new HashMap<>();
            row.put("id", record.getId());
            row.put("name", name);
            row.put("period", record.getPeriod());
            row.put("owner", "系统");
            row.put("updatedAt", record.getCreatedAt() != null ? record.getCreatedAt().format(DATETIME) : "");
            row.put("status", record.getContent() != null ? "ready" : "pending");
            row.put("generatedToday", record.getCreatedAt() != null && record.getCreatedAt().toLocalDate().equals(today));
            return row;
        }).toList();
        return Result.ok(Map.of("items", items));
    }

    @PostMapping("/generate")
    public Result<Map<String, Object>> generate() {
        ReportTemplate template = templateMapper.selectOne(new QueryWrapper<ReportTemplate>().last("LIMIT 1"));
        if (template == null) {
            template = new ReportTemplate();
            template.setName("默认整改报告");
            template.setContent("默认模板");
            template.setCreatedAt(LocalDateTime.now());
            templateMapper.insert(template);
        }
        ReportRecord record = new ReportRecord();
        record.setTemplateId(template.getId());
        record.setPeriod(LocalDate.now().toString());
        record.setContent("自动生成");
        record.setCreatedAt(LocalDateTime.now());
        recordMapper.insert(record);
        return Result.ok(Map.of("status", "queued"));
    }
}
