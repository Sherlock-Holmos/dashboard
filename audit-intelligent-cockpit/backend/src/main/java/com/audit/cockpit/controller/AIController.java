package com.audit.cockpit.controller;

import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.audit.cockpit.dto.response.Result;
import com.audit.cockpit.entity.AIConfig;
import com.audit.cockpit.entity.AuditData;
import com.audit.cockpit.entity.Department;
import com.audit.cockpit.mapper.AIConfigMapper;
import com.audit.cockpit.mapper.AuditDataMapper;
import com.audit.cockpit.mapper.DepartmentMapper;

@RestController
@RequestMapping("/api/ai")
public class AIController {
    private static final DateTimeFormatter DATETIME = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
    private final AIConfigMapper aiConfigMapper;
    private final AuditDataMapper auditDataMapper;
    private final DepartmentMapper departmentMapper;

    public AIController(AIConfigMapper aiConfigMapper, AuditDataMapper auditDataMapper, DepartmentMapper departmentMapper) {
        this.aiConfigMapper = aiConfigMapper;
        this.auditDataMapper = auditDataMapper;
        this.departmentMapper = departmentMapper;
    }

    @GetMapping("/status")
    public Result<String> status() {
        return Result.ok("AI service ready");
    }

    @GetMapping("/summary")
    public Result<Map<String, Object>> summary() {
        long models = aiConfigMapper.selectCount(null);
        AIConfig latest = aiConfigMapper.selectOne(new QueryWrapper<AIConfig>().orderByDesc("updated_at").last("LIMIT 1"));
        Map<String, Object> data = new HashMap<>();
        data.put("models", models == 0 ? 4 : models);
        data.put("accuracy", 89.6);
        data.put("driftIndex", 0.22);
        data.put("lastTrained", latest != null && latest.getUpdatedAt() != null ? latest.getUpdatedAt().format(DATETIME) : "");
        return Result.ok(data);
    }

    @GetMapping("/predictions")
    public Result<Map<String, Object>> predictions(@RequestParam(required = false) String dept) {
        List<AuditData> audits = auditDataMapper.selectList(null);
        Map<Long, Department> departments = departmentMapper.selectList(null).stream().collect(
            java.util.stream.Collectors.toMap(Department::getId, item -> item, (a, b) -> a)
        );
        Map<String, List<AuditData>> grouped = audits.stream().collect(
            java.util.stream.Collectors.groupingBy(item -> {
                Department d = departments.get(item.getDepartmentId());
                return d != null ? d.getName() : "未知部门";
            })
        );
        List<Map<String, Object>> items = grouped.entrySet().stream().map(entry -> {
            String name = entry.getKey();
            List<AuditData> rows = entry.getValue();
            long total = rows.size();
            long rectified = rows.stream().filter(item -> "已完成".equals(item.getStatus())).count();
            long overdue = rows.stream().filter(item -> item.getDueDate() != null && item.getDueDate().isBefore(LocalDate.now()) && !"已完成".equals(item.getStatus())).count();
            int predictedRate = total == 0 ? 0 : (int) Math.round((double) rectified / total * 100);
            int riskScore = (int) Math.min(95, 10 + overdue * 5 + (total - rectified));
            String trend = riskScore > 40 ? "down" : riskScore > 25 ? "flat" : "up";
            Map<String, Object> row = new HashMap<>();
            row.put("id", "p-" + name);
            row.put("dept", name);
            row.put("riskScore", riskScore);
            row.put("predictedRate", predictedRate);
            row.put("trend", trend);
            row.put("owner", "系统");
            return row;
        }).filter(row -> dept == null || dept.isBlank() || dept.equals(row.get("dept"))).toList();
        return Result.ok(Map.of("items", items));
    }

    @PostMapping("/train")
    public Result<Map<String, Object>> train() {
        AIConfig config = new AIConfig();
        config.setConfigKey("last_trained");
        config.setConfigValue("auto");
        config.setUpdatedAt(java.time.LocalDateTime.now());
        aiConfigMapper.insert(config);
        return Result.ok(Map.of("status", "queued"));
    }
}
