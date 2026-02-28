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
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.audit.cockpit.dto.response.Result;
import com.audit.cockpit.entity.DashboardItem;
import com.audit.cockpit.mapper.DashboardItemMapper;

@RestController
@RequestMapping("/api/dashboards")
public class DashboardManageController {
    private static final DateTimeFormatter DATETIME = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
    private final DashboardItemMapper dashboardItemMapper;

    public DashboardManageController(DashboardItemMapper dashboardItemMapper) {
        this.dashboardItemMapper = dashboardItemMapper;
    }

    @GetMapping
    public Result<Map<String, Object>> list(
        @RequestParam(required = false) String keyword,
        @RequestParam(required = false) String status,
        @RequestParam(required = false) String owner,
        @RequestParam(required = false) String category
    ) {
        QueryWrapper<DashboardItem> wrapper = new QueryWrapper<>();
        if (keyword != null && !keyword.isBlank()) {
            wrapper.like("name", keyword);
        }
        if (status != null && !status.isBlank()) {
            wrapper.eq("status", status);
        }
        if (owner != null && !owner.isBlank()) {
            wrapper.like("owner", owner);
        }
        if (category != null && !category.isBlank()) {
            wrapper.eq("category", category);
        }
        wrapper.orderByDesc("updated_at");
        List<DashboardItem> items = dashboardItemMapper.selectList(wrapper);
        List<Map<String, Object>> data = items.stream().map(item -> {
            Map<String, Object> row = new HashMap<>();
            row.put("id", item.getId());
            row.put("name", item.getName());
            row.put("category", item.getCategory());
            row.put("owner", item.getOwner());
            row.put("status", item.getStatus());
            row.put("shared", item.getShared() != null && item.getShared() == 1);
            row.put("updatedAt", item.getUpdatedAt() != null ? item.getUpdatedAt().format(DATETIME) : "");
            return row;
        }).toList();
        return Result.ok(Map.of("items", data));
    }

    @PostMapping
    public Result<Map<String, Object>> create(@RequestBody Map<String, Object> body) {
        DashboardItem item = new DashboardItem();
        item.setName(String.valueOf(body.get("name")));
        item.setCategory(String.valueOf(body.get("category")));
        item.setOwner(String.valueOf(body.get("owner")));
        item.setStatus("draft");
        item.setShared(0);
        item.setUpdatedAt(LocalDateTime.now());
        dashboardItemMapper.insert(item);
        return Result.ok(Map.of("id", item.getId()));
    }

    @PostMapping("/share")
    public Result<Map<String, Object>> share(@RequestBody Map<String, Object> body) {
        updateShared(body.get("id"), 1);
        return Result.ok(Map.of("shared", true));
    }

    @PostMapping("/publish")
    public Result<Map<String, Object>> publish(@RequestBody Map<String, Object> body) {
        Object id = body.get("id");
        Object status = body.get("status");
        if (id != null && status != null) {
            DashboardItem update = new DashboardItem();
            update.setId(Long.valueOf(String.valueOf(id)));
            update.setStatus(String.valueOf(status));
            update.setUpdatedAt(LocalDateTime.now());
            dashboardItemMapper.updateById(update);
        }
        return Result.ok(Map.of("status", status));
    }

    @PostMapping("/copy")
    public Result<Map<String, Object>> copy(@RequestBody Map<String, Object> body) {
        Object id = body.get("id");
        if (id != null) {
            DashboardItem origin = dashboardItemMapper.selectById(Long.valueOf(String.valueOf(id)));
            if (origin != null) {
                DashboardItem item = new DashboardItem();
                item.setName(origin.getName() + " - 副本");
                item.setCategory(origin.getCategory());
                item.setOwner(origin.getOwner());
                item.setStatus("draft");
                item.setShared(0);
                item.setUpdatedAt(LocalDateTime.now());
                dashboardItemMapper.insert(item);
                return Result.ok(Map.of("id", item.getId()));
            }
        }
        return Result.ok(Map.of("id", ""));
    }

    @PostMapping("/move")
    public Result<Map<String, Object>> move(@RequestBody Map<String, Object> body) {
        Object id = body.get("id");
        Object category = body.get("category");
        if (id != null && category != null) {
            DashboardItem update = new DashboardItem();
            update.setId(Long.valueOf(String.valueOf(id)));
            update.setCategory(String.valueOf(category));
            update.setUpdatedAt(LocalDateTime.now());
            dashboardItemMapper.updateById(update);
        }
        return Result.ok(Map.of("category", category));
    }

    @PostMapping("/rename")
    public Result<Map<String, Object>> rename(@RequestBody Map<String, Object> body) {
        Object id = body.get("id");
        Object name = body.get("name");
        if (id != null && name != null) {
            DashboardItem update = new DashboardItem();
            update.setId(Long.valueOf(String.valueOf(id)));
            update.setName(String.valueOf(name));
            update.setUpdatedAt(LocalDateTime.now());
            dashboardItemMapper.updateById(update);
        }
        return Result.ok(Map.of("name", name));
    }

    @PostMapping("/delete")
    public Result<Map<String, Object>> delete(@RequestBody Map<String, Object> body) {
        Object id = body.get("id");
        if (id != null) {
            dashboardItemMapper.deleteById(Long.valueOf(String.valueOf(id)));
        }
        return Result.ok(Map.of("removed", true));
    }

    private void updateShared(Object id, int shared) {
        if (id != null) {
            DashboardItem update = new DashboardItem();
            update.setId(Long.valueOf(String.valueOf(id)));
            update.setShared(shared);
            update.setUpdatedAt(LocalDateTime.now());
            dashboardItemMapper.updateById(update);
        }
    }
}
