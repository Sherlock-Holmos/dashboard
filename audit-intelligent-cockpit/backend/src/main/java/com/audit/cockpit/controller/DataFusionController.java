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
import com.audit.cockpit.entity.DataModel;
import com.audit.cockpit.entity.DataSource;
import com.audit.cockpit.mapper.DataModelMapper;
import com.audit.cockpit.mapper.DataSourceMapper;

@RestController
@RequestMapping("/api")
public class DataFusionController {
    private static final DateTimeFormatter DATETIME = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
    private final DataSourceMapper dataSourceMapper;
    private final DataModelMapper dataModelMapper;

    public DataFusionController(DataSourceMapper dataSourceMapper, DataModelMapper dataModelMapper) {
        this.dataSourceMapper = dataSourceMapper;
        this.dataModelMapper = dataModelMapper;
    }

    @GetMapping("/data-sources/overview")
    public Result<Map<String, Object>> overview() {
        long total = dataSourceMapper.selectCount(null);
        long healthy = dataSourceMapper.selectCount(new QueryWrapper<DataSource>().eq("status", "healthy"));
        long warning = total - healthy;
        DataSource latest = dataSourceMapper.selectOne(new QueryWrapper<DataSource>().orderByDesc("last_sync").last("LIMIT 1"));
        Map<String, Object> data = new HashMap<>();
        data.put("totalSources", total);
        data.put("healthySources", healthy);
        data.put("warningSources", warning);
        data.put("lastSync", latest != null && latest.getLastSync() != null ? latest.getLastSync().format(DATETIME) : "");
        return Result.ok(data);
    }

    @GetMapping("/data-sources/list")
    public Result<Map<String, Object>> list() {
        List<DataSource> sources = dataSourceMapper.selectList(new QueryWrapper<DataSource>().orderByDesc("last_sync"));
        List<Map<String, Object>> items = sources.stream().map(item -> {
            Map<String, Object> row = new HashMap<>();
            row.put("id", item.getId());
            row.put("name", item.getName());
            row.put("type", item.getType());
            row.put("owner", item.getOwner());
            row.put("status", item.getStatus());
            row.put("quality", item.getQuality());
            row.put("rows", item.getRows());
            row.put("lastSync", item.getLastSync() != null ? item.getLastSync().format(DATETIME) : "");
            return row;
        }).toList();
        return Result.ok(Map.of("items", items));
    }

    @GetMapping("/data-models/list")
    public Result<Map<String, Object>> models() {
        List<DataModel> models = dataModelMapper.selectList(new QueryWrapper<DataModel>().orderByDesc("updated_at"));
        List<Map<String, Object>> items = models.stream().map(item -> {
            Map<String, Object> row = new HashMap<>();
            row.put("id", item.getId());
            row.put("name", item.getName());
            row.put("domain", item.getDomain());
            row.put("owner", item.getOwner());
            row.put("updatedAt", item.getUpdatedAt() != null ? item.getUpdatedAt().format(DATETIME) : "");
            row.put("status", item.getStatus());
            return row;
        }).toList();
        return Result.ok(Map.of("items", items));
    }
}
