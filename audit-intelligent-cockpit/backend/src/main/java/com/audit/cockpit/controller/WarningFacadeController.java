package com.audit.cockpit.controller;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.audit.cockpit.dto.response.Result;
import com.audit.cockpit.entity.AuditData;
import com.audit.cockpit.entity.Department;
import com.audit.cockpit.entity.WarningRecord;
import com.audit.cockpit.mapper.AuditDataMapper;
import com.audit.cockpit.mapper.DepartmentMapper;
import com.audit.cockpit.mapper.WarningRecordMapper;

@RestController
@RequestMapping("/api/warning")
public class WarningFacadeController {
    private static final DateTimeFormatter DATETIME = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
    private final WarningRecordMapper warningRecordMapper;
    private final AuditDataMapper auditDataMapper;
    private final DepartmentMapper departmentMapper;

    public WarningFacadeController(WarningRecordMapper warningRecordMapper, AuditDataMapper auditDataMapper, DepartmentMapper departmentMapper) {
        this.warningRecordMapper = warningRecordMapper;
        this.auditDataMapper = auditDataMapper;
        this.departmentMapper = departmentMapper;
    }

    @GetMapping("/summary")
    public Result<Map<String, Object>> summary() {
        List<WarningRecord> records = warningRecordMapper.selectList(null);
        long total = records.size();
        long critical = records.stream().filter(item -> "3".equals(item.getLevel())).count();
        long pending = records.stream().filter(item -> "pending".equals(item.getStatus())).count();
        long resolved = records.stream().filter(item -> "resolved".equals(item.getStatus())).count();
        Map<String, Object> data = new HashMap<>();
        data.put("total", total);
        data.put("critical", critical);
        data.put("pending", pending);
        data.put("resolved", resolved);
        return Result.ok(data);
    }

    @GetMapping("/list")
    public Result<Map<String, Object>> list() {
        List<WarningRecord> records = warningRecordMapper.selectList(new QueryWrapper<WarningRecord>().orderByDesc("created_at"));
        Map<Long, AuditData> audits = auditDataMapper.selectList(null).stream().collect(
            java.util.stream.Collectors.toMap(AuditData::getId, item -> item, (a, b) -> a)
        );
        Map<Long, Department> departments = departmentMapper.selectList(null).stream().collect(
            java.util.stream.Collectors.toMap(Department::getId, item -> item, (a, b) -> a)
        );
        List<Map<String, Object>> items = records.stream().map(record -> {
            AuditData audit = audits.get(record.getAuditId());
            Department dept = audit != null ? departments.get(audit.getDepartmentId()) : null;
            Map<String, Object> row = new HashMap<>();
            row.put("id", record.getId());
            row.put("dept", dept != null ? dept.getName() : "未分配");
            row.put("title", record.getMessage());
            row.put("level", record.getLevel() != null ? Integer.parseInt(record.getLevel()) : 1);
            row.put("status", record.getStatus());
            row.put("owner", audit != null ? audit.getOwner() : "系统");
            row.put("overdueDays", 0);
            row.put("dueDate", "");
            row.put("createdAt", record.getCreatedAt() != null ? record.getCreatedAt().format(DATETIME) : "");
            return row;
        }).toList();
        return Result.ok(Map.of("items", items));
    }

    @PostMapping("/ack")
    public Result<Map<String, Object>> ack(@RequestBody Map<String, Object> body) {
        updateStatus(body.get("id"), "ack");
        return Result.ok(Map.of("id", body.get("id"), "status", "ack"));
    }

    @PostMapping("/resolve")
    public Result<Map<String, Object>> resolve(@RequestBody Map<String, Object> body) {
        updateStatus(body.get("id"), "resolved");
        return Result.ok(Map.of("id", body.get("id"), "status", "resolved"));
    }

    private void updateStatus(Object id, String status) {
        if (id != null) {
            WarningRecord update = new WarningRecord();
            update.setId(Long.valueOf(String.valueOf(id)));
            update.setStatus(status);
            update.setCreatedAt(LocalDateTime.now());
            warningRecordMapper.updateById(update);
        }
    }
}
