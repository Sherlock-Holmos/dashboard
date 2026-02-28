package com.audit.cockpit.controller;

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
import com.audit.cockpit.entity.Announcement;
import com.audit.cockpit.entity.LoginLog;
import com.audit.cockpit.entity.OperationLog;
import com.audit.cockpit.entity.Permission;
import com.audit.cockpit.entity.Role;
import com.audit.cockpit.entity.SystemConfig;
import com.audit.cockpit.entity.UpdateRecord;
import com.audit.cockpit.entity.User;
import com.audit.cockpit.mapper.AnnouncementMapper;
import com.audit.cockpit.mapper.LoginLogMapper;
import com.audit.cockpit.mapper.OperationLogMapper;
import com.audit.cockpit.mapper.PermissionMapper;
import com.audit.cockpit.mapper.RoleMapper;
import com.audit.cockpit.mapper.SystemConfigMapper;
import com.audit.cockpit.mapper.UpdateRecordMapper;
import com.audit.cockpit.mapper.UserMapper;
import com.audit.cockpit.service.PermissionService;

@RestController
@RequestMapping("/api/system")
public class SystemFacadeController {
    private static final DateTimeFormatter DATETIME = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
    private final SystemConfigMapper systemConfigMapper;
    private final UserMapper userMapper;
    private final RoleMapper roleMapper;
    private final PermissionMapper permissionMapper;
    private final LoginLogMapper loginLogMapper;
    private final OperationLogMapper operationLogMapper;
    private final UpdateRecordMapper updateRecordMapper;
    private final AnnouncementMapper announcementMapper;

    public SystemFacadeController(
        SystemConfigMapper systemConfigMapper,
        UserMapper userMapper,
        RoleMapper roleMapper,
        PermissionMapper permissionMapper,
        LoginLogMapper loginLogMapper,
        OperationLogMapper operationLogMapper,
        UpdateRecordMapper updateRecordMapper,
        AnnouncementMapper announcementMapper
    ) {
        this.systemConfigMapper = systemConfigMapper;
        this.userMapper = userMapper;
        this.roleMapper = roleMapper;
        this.permissionMapper = permissionMapper;
        this.loginLogMapper = loginLogMapper;
        this.operationLogMapper = operationLogMapper;
        this.updateRecordMapper = updateRecordMapper;
        this.announcementMapper = announcementMapper;
    }

    @GetMapping("/config")
    public Result<Map<String, Object>> config() {
        Map<String, String> configMap = loadConfigMap();
        Map<String, Object> data = new HashMap<>();
        data.put("threshold", parseInt(configMap.get("alert.threshold"), 35));
        data.put("syncInterval", parseInt(configMap.get("sync.interval"), 5));
        data.put("reportWindow", parseInt(configMap.get("report.window"), 30));
        String channels = configMap.getOrDefault("alert.channels", "短信,企业微信,邮件");
        data.put("alertChannels", List.of(channels.split(",")));
        return Result.ok(data);
    }

    @PostMapping("/config")
    public Result<Map<String, Object>> saveConfig(@RequestBody Map<String, Object> body) {
        upsertConfig("alert.threshold", String.valueOf(body.get("threshold")));
        upsertConfig("sync.interval", String.valueOf(body.get("syncInterval")));
        upsertConfig("report.window", String.valueOf(body.get("reportWindow")));
        Object channels = body.get("alertChannels");
        if (channels instanceof List<?> list) {
            upsertConfig("alert.channels", String.join(",", list.stream().map(String::valueOf).toList()));
        }
        return Result.ok(body);
    }

    @GetMapping("/users")
    public Result<Map<String, Object>> users() {
        List<User> users = userMapper.selectList(null);
        Map<Long, Role> roles = roleMapper.selectList(null).stream().collect(
            java.util.stream.Collectors.toMap(Role::getId, item -> item, (a, b) -> a)
        );
        List<Map<String, Object>> items = users.stream().map(user -> {
            Role role = roles.get(user.getRoleId());
            Map<String, Object> row = new HashMap<>();
            row.put("id", user.getId());
            row.put("name", user.getUsername());
            row.put("dept", user.getDept() != null ? user.getDept() : "未分配");
            row.put("role", mapRoleCode(role != null ? role.getCode() : "USER"));
            row.put("status", user.getStatus() != null && user.getStatus() == 1 ? "active" : "inactive");
            return row;
        }).toList();
        return Result.ok(Map.of("items", items));
    }

    @PostMapping("/users/update")
    public Result<Map<String, Object>> updateUser(@RequestBody Map<String, Object> body) {
        Object id = body.get("id");
        if (id != null) {
            User update = new User();
            update.setId(Long.valueOf(String.valueOf(id)));
            if (body.get("status") != null) {
                update.setStatus("active".equals(body.get("status")) ? 1 : 0);
            }
            if (body.get("dept") != null) {
                update.setDept(String.valueOf(body.get("dept")));
            }
            if (body.get("role") != null) {
                String roleCode = mapRoleToCode(String.valueOf(body.get("role")));
                Role role = roleMapper.selectOne(new QueryWrapper<Role>().eq("code", roleCode).last("LIMIT 1"));
                if (role != null) {
                    update.setRoleId(role.getId());
                }
            }
            userMapper.updateById(update);
        }
        return Result.ok(body);
    }

    @GetMapping("/roles")
    public Result<Map<String, Object>> roles() {
        List<Role> roles = roleMapper.selectList(null);
        List<Map<String, Object>> items = roles.stream().map(role -> {
            List<Permission> permissions = permissionMapper.findByRoleId(role.getId());
            Map<String, Object> row = new HashMap<>();
            row.put("id", role.getId());
            row.put("name", role.getName());
            row.put("permissions", permissions.stream().map(Permission::getCode).toList());
            return row;
        }).toList();
        return Result.ok(Map.of("items", items));
    }

    @GetMapping("/permissions")
    public Result<Map<String, Object>> permissions() {
        List<Permission> list = permissionMapper.selectList(null);
        List<Map<String, Object>> items = list.stream().map(permission -> {
            Map<String, Object> row = new HashMap<>();
            row.put("module", permission.getName());
            row.put("code", permission.getCode());
            row.put("desc", permission.getName());
            return row;
        }).toList();
        return Result.ok(Map.of("items", items));
    }

    @GetMapping("/logins")
    public Result<Map<String, Object>> logins() {
        List<LoginLog> logs = loginLogMapper.selectList(new QueryWrapper<LoginLog>().orderByDesc("time"));
        Map<Long, User> users = userMapper.selectList(null).stream().collect(
            java.util.stream.Collectors.toMap(User::getId, item -> item, (a, b) -> a)
        );
        List<Map<String, Object>> items = logs.stream().map(log -> {
            User user = users.get(log.getUserId());
            Map<String, Object> row = new HashMap<>();
            row.put("id", log.getId());
            row.put("user", user != null ? user.getUsername() : "未知");
            row.put("role", log.getRole());
            row.put("ip", log.getIp());
            row.put("time", log.getTime() != null ? log.getTime().format(DATETIME) : "");
            row.put("status", log.getStatus());
            return row;
        }).toList();
        return Result.ok(Map.of("items", items));
    }

    @GetMapping("/operations")
    public Result<Map<String, Object>> operations() {
        List<OperationLog> logs = operationLogMapper.selectList(new QueryWrapper<OperationLog>().orderByDesc("created_at"));
        Map<Long, User> users = userMapper.selectList(null).stream().collect(
            java.util.stream.Collectors.toMap(User::getId, item -> item, (a, b) -> a)
        );
        List<Map<String, Object>> items = logs.stream().map(log -> {
            User user = users.get(log.getUserId());
            Map<String, Object> row = new HashMap<>();
            row.put("id", log.getId());
            row.put("user", user != null ? user.getUsername() : "未知");
            row.put("action", log.getAction());
            row.put("resource", log.getAction());
            row.put("time", log.getCreatedAt() != null ? log.getCreatedAt().format(DATETIME) : "");
            return row;
        }).toList();
        return Result.ok(Map.of("items", items));
    }

    @GetMapping("/updates")
    public Result<Map<String, Object>> updates() {
        List<UpdateRecord> records = updateRecordMapper.selectList(new QueryWrapper<UpdateRecord>().orderByDesc("release_date"));
        List<Map<String, Object>> items = records.stream().map(record -> {
            Map<String, Object> row = new HashMap<>();
            row.put("id", record.getId());
            row.put("version", record.getVersion());
            row.put("title", record.getTitle());
            row.put("date", record.getReleaseDate() != null ? record.getReleaseDate().toString() : "");
            row.put("status", record.getStatus());
            return row;
        }).toList();
        return Result.ok(Map.of("items", items));
    }

    @GetMapping("/announcements")
    public Result<Map<String, Object>> announcements() {
        List<Announcement> list = announcementMapper.selectList(new QueryWrapper<Announcement>().orderByDesc("created_at"));
        List<Map<String, Object>> items = list.stream().map(item -> {
            Map<String, Object> row = new HashMap<>();
            row.put("id", item.getId());
            row.put("title", item.getTitle());
            row.put("publisher", item.getPublisher());
            row.put("time", item.getCreatedAt() != null ? item.getCreatedAt().format(DATETIME) : "");
            return row;
        }).toList();
        return Result.ok(Map.of("items", items));
    }

    @PostMapping("/announcements")
    public Result<Map<String, Object>> publish(@RequestBody Map<String, Object> body) {
        Announcement announcement = new Announcement();
        announcement.setTitle(String.valueOf(body.get("title")));
        announcement.setContent(String.valueOf(body.get("content")));
        announcement.setPublisher("管理员");
        announcement.setCreatedAt(java.time.LocalDateTime.now());
        announcementMapper.insert(announcement);
        return Result.ok(body);
    }

    private Map<String, String> loadConfigMap() {
        List<SystemConfig> configs = systemConfigMapper.selectList(null);
        Map<String, String> map = new HashMap<>();
        for (SystemConfig config : configs) {
            map.put(config.getConfigKey(), config.getConfigValue());
        }
        return map;
    }

    private void upsertConfig(String key, String value) {
        SystemConfig existing = systemConfigMapper.selectOne(new QueryWrapper<SystemConfig>().eq("config_key", key).last("LIMIT 1"));
        if (existing == null) {
            SystemConfig config = new SystemConfig();
            config.setConfigKey(key);
            config.setConfigValue(value);
            config.setUpdatedAt(java.time.LocalDateTime.now());
            systemConfigMapper.insert(config);
        } else {
            existing.setConfigValue(value);
            existing.setUpdatedAt(java.time.LocalDateTime.now());
            systemConfigMapper.updateById(existing);
        }
    }

    private int parseInt(String value, int fallback) {
        if (value == null) return fallback;
        try {
            return Integer.parseInt(value.trim());
        } catch (NumberFormatException ex) {
            return fallback;
        }
    }

    private String mapRoleCode(String roleCode) {
        return switch (roleCode.toUpperCase()) {
            case "ADMIN" -> "admin";
            case "ANALYST" -> "analyst";
            case "OPERATOR" -> "operator";
            case "VIEWER" -> "viewer";
            default -> "viewer";
        };
    }

    private String mapRoleToCode(String role) {
        return switch (role) {
            case "admin" -> "ADMIN";
            case "analyst" -> "ANALYST";
            case "operator" -> "OPERATOR";
            case "viewer" -> "VIEWER";
            default -> "VIEWER";
        };
    }
}
