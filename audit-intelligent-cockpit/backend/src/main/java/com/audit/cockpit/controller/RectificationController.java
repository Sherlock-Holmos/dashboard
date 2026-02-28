package com.audit.cockpit.controller;

import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.audit.cockpit.dto.response.Result;
import com.audit.cockpit.entity.AuditData;
import com.audit.cockpit.entity.Department;
import com.audit.cockpit.mapper.AuditDataMapper;
import com.audit.cockpit.mapper.DepartmentMapper;

@RestController
@RequestMapping("/api/rectification")
public class RectificationController {
    private static final DateTimeFormatter DATE = DateTimeFormatter.ofPattern("yyyy-MM-dd");
    private final AuditDataMapper auditDataMapper;
    private final DepartmentMapper departmentMapper;

    public RectificationController(AuditDataMapper auditDataMapper, DepartmentMapper departmentMapper) {
        this.auditDataMapper = auditDataMapper;
        this.departmentMapper = departmentMapper;
    }

    @GetMapping("/summary")
    public Result<Map<String, Object>> summary() {
        List<AuditData> items = auditDataMapper.selectList(null);
        long total = items.size();
        long inProgress = items.stream().filter(item -> "in_progress".equals(resolveStatus(item))).count();
        long overdue = items.stream().filter(item -> "overdue".equals(resolveStatus(item))).count();
        long closed = items.stream().filter(item -> "closed".equals(resolveStatus(item))).count();
        Map<String, Object> data = new HashMap<>();
        data.put("total", total);
        data.put("inProgress", inProgress);
        data.put("overdue", overdue);
        data.put("closed", closed);
        return Result.ok(data);
    }

    @GetMapping("/tasks")
    public Result<Map<String, Object>> tasks(@RequestParam(required = false) String status, @RequestParam(required = false) String dept) {
        List<AuditData> items = auditDataMapper.selectList(new QueryWrapper<AuditData>().orderByDesc("created_at"));
        List<Map<String, Object>> list = items.stream().map(item -> {
            Map<String, Object> row = new HashMap<>();
            Department department = departmentMapper.selectById(item.getDepartmentId());
            String resolvedStatus = resolveStatus(item);
            row.put("id", item.getId());
            row.put("title", item.getIssueType());
            row.put("dept", department != null ? department.getName() : "未分配");
            row.put("owner", item.getOwner());
            row.put("dueDate", item.getDueDate() != null ? item.getDueDate().format(DATE) : "");
            row.put("status", resolvedStatus);
            row.put("measure", "整改措施待完善");
            return row;
        }).filter(row -> status == null || status.isBlank() || status.equals(row.get("status")))
          .filter(row -> dept == null || dept.isBlank() || String.valueOf(row.get("dept")).contains(dept))
          .toList();
        return Result.ok(Map.of("items", list));
    }

    @PostMapping("/assign")
    public Result<Map<String, Object>> assign(@RequestBody Map<String, Object> body) {
        Object id = body.get("id");
        Object owner = body.get("owner");
        if (id != null) {
            AuditData update = new AuditData();
            update.setId(Long.valueOf(String.valueOf(id)));
            update.setOwner(owner != null ? String.valueOf(owner) : "");
            auditDataMapper.updateById(update);
        }
        return Result.ok(Map.of("id", id, "owner", owner));
    }

    @PostMapping("/close")
    public Result<Map<String, Object>> close(@RequestBody Map<String, Object> body) {
        Object id = body.get("id");
        if (id != null) {
            AuditData update = new AuditData();
            update.setId(Long.valueOf(String.valueOf(id)));
            update.setStatus("已完成");
            update.setCompletedDate(LocalDate.now());
            auditDataMapper.updateById(update);
        }
        return Result.ok(Map.of("id", id, "status", "closed"));
    }

    private String resolveStatus(AuditData item) {
        if (item.getStatus() != null && item.getStatus().equals("已完成")) {
            return "closed";
        }
        if (item.getDueDate() != null && item.getDueDate().isBefore(LocalDate.now())) {
            return "overdue";
        }
        return "in_progress";
    }
}
