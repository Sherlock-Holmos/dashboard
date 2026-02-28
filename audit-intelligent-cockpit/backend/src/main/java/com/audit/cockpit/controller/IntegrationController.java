package com.audit.cockpit.controller;

import java.time.format.DateTimeFormatter;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.audit.cockpit.dto.response.Result;
import com.audit.cockpit.entity.IntegrationHook;
import com.audit.cockpit.entity.IntegrationSystem;
import com.audit.cockpit.mapper.IntegrationHookMapper;
import com.audit.cockpit.mapper.IntegrationSystemMapper;

@RestController
@RequestMapping("/api/integration")
public class IntegrationController {
    private static final DateTimeFormatter DATETIME = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
    private final IntegrationSystemMapper systemMapper;
    private final IntegrationHookMapper hookMapper;

    public IntegrationController(IntegrationSystemMapper systemMapper, IntegrationHookMapper hookMapper) {
        this.systemMapper = systemMapper;
        this.hookMapper = hookMapper;
    }

    @GetMapping("/status")
    public Result<Map<String, Object>> status() {
        long total = systemMapper.selectCount(null);
        long online = systemMapper.selectCount(new QueryWrapper<IntegrationSystem>().eq("status", "online"));
        double successRate = total == 0 ? 0 : Math.round(((double) online / total) * 1000.0) / 10.0;
        IntegrationSystem latest = systemMapper.selectOne(new QueryWrapper<IntegrationSystem>().orderByDesc("last_sync").last("LIMIT 1"));
        Map<String, Object> data = new HashMap<>();
        data.put("systems", total);
        data.put("successRate", successRate);
        data.put("latency", 240);
        data.put("lastSync", latest != null && latest.getLastSync() != null ? latest.getLastSync().format(DATETIME) : "");
        return Result.ok(data);
    }

    @GetMapping("/list")
    public Result<Map<String, Object>> list() {
        List<IntegrationSystem> systems = systemMapper.selectList(new QueryWrapper<IntegrationSystem>().orderByDesc("last_sync"));
        List<Map<String, Object>> items = systems.stream().map(item -> {
            Map<String, Object> row = new HashMap<>();
            row.put("id", item.getId());
            row.put("name", item.getName());
            row.put("type", item.getType());
            row.put("owner", item.getOwner());
            row.put("status", item.getStatus());
            row.put("lastSync", item.getLastSync() != null ? item.getLastSync().format(DATETIME) : "");
            return row;
        }).toList();
        return Result.ok(Map.of("items", items));
    }

    @GetMapping("/hooks")
    public Result<Map<String, Object>> hooks() {
        List<IntegrationHook> hooks = hookMapper.selectList(new QueryWrapper<IntegrationHook>().orderByDesc("last_push"));
        List<Map<String, Object>> items = hooks.stream().map(item -> {
            Map<String, Object> row = new HashMap<>();
            row.put("id", item.getId());
            row.put("channel", item.getChannel());
            row.put("endpoint", item.getEndpoint());
            row.put("status", item.getStatus());
            row.put("lastPush", item.getLastPush() != null ? item.getLastPush().format(DATETIME) : "");
            return row;
        }).toList();
        return Result.ok(Map.of("items", items));
    }
}
