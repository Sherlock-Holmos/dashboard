package com.audit.cockpit.mock;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public final class MockDataProvider {
    private MockDataProvider() {
    }

    public static Map<String, Object> buildDataSourcesOverview() {
        List<Map<String, Object>> sources = buildDataSources();
        long healthy = sources.stream().filter(item -> "healthy".equals(item.get("status"))).count();
        long warning = sources.size() - healthy;
        Map<String, Object> overview = new HashMap<>();
        overview.put("totalSources", sources.size());
        overview.put("healthySources", healthy);
        overview.put("warningSources", warning);
        overview.put("lastSync", "2026-02-10 09:20");
        return overview;
    }

    public static List<Map<String, Object>> buildDataSources() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap(
            "id", "ds-01",
            "name", "ERP 采购系统",
            "type", "数据库",
            "owner", "李娜",
            "status", "healthy",
            "quality", 96,
            "rows", 3200,
            "lastSync", "2026-02-10 09:10"
        ));
        items.add(buildMap(
            "id", "ds-02",
            "name", "审计台账",
            "type", "业务系统",
            "owner", "张伟",
            "status", "healthy",
            "quality", 92,
            "rows", 1800,
            "lastSync", "2026-02-10 09:10"
        ));
        items.add(buildMap(
            "id", "ds-03",
            "name", "工程管理日志",
            "type", "日志",
            "owner", "赵强",
            "status", "warning",
            "quality", 85,
            "rows", 2600,
            "lastSync", "2026-02-10 08:40"
        ));
        items.add(buildMap(
            "id", "ds-04",
            "name", "外部监管接口",
            "type", "API",
            "owner", "王敏",
            "status", "healthy",
            "quality", 94,
            "rows", 1400,
            "lastSync", "2026-02-10 09:10"
        ));
        items.add(buildMap(
            "id", "ds-05",
            "name", "整改文件库",
            "type", "文件",
            "owner", "陈浩",
            "status", "warning",
            "quality", 81,
            "rows", 980,
            "lastSync", "2026-02-10 08:50"
        ));
        return items;
    }

    public static List<Map<String, Object>> buildDataModels() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("id", "dm-01", "name", "整改任务事实表", "domain", "整改管理", "owner", "李娜", "updatedAt", "2026-02-09", "status", "ready"));
        items.add(buildMap("id", "dm-02", "name", "风险预警指标", "domain", "预警中心", "owner", "赵强", "updatedAt", "2026-02-08", "status", "ready"));
        items.add(buildMap("id", "dm-03", "name", "审计问题维度", "domain", "审计分析", "owner", "王敏", "updatedAt", "2026-02-06", "status", "draft"));
        items.add(buildMap("id", "dm-04", "name", "部门画像模型", "domain", "数据融合", "owner", "张伟", "updatedAt", "2026-02-05", "status", "draft"));
        return items;
    }

    public static List<Map<String, Object>> buildRectificationTasks() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap(
            "id", "rt-01",
            "title", "采购合同审核不一致",
            "dept", "采购部",
            "owner", "陈浩",
            "dueDate", "2026-02-18",
            "status", "in_progress",
            "measure", "补齐审批流程并复核"
        ));
        items.add(buildMap(
            "id", "rt-02",
            "title", "工程预算执行偏差",
            "dept", "工程部",
            "owner", "赵强",
            "dueDate", "2026-02-14",
            "status", "overdue",
            "measure", "优化预算校验与跟踪"
        ));
        items.add(buildMap(
            "id", "rt-03",
            "title", "权限清理未及时更新",
            "dept", "信息部",
            "owner", "张伟",
            "dueDate", "2026-02-20",
            "status", "in_progress",
            "measure", "补充权限巡检机制"
        ));
        items.add(buildMap(
            "id", "rt-04",
            "title", "费用报销凭证不完整",
            "dept", "财务部",
            "owner", "李娜",
            "dueDate", "2026-02-10",
            "status", "closed",
            "measure", "完善凭证校验规则"
        ));
        return items;
    }

    public static Map<String, Object> buildRectificationSummary(List<Map<String, Object>> items) {
        long total = items.size();
        long inProgress = items.stream().filter(item -> "in_progress".equals(item.get("status"))).count();
        long overdue = items.stream().filter(item -> "overdue".equals(item.get("status"))).count();
        long closed = items.stream().filter(item -> "closed".equals(item.get("status"))).count();
        Map<String, Object> summary = new HashMap<>();
        summary.put("total", total);
        summary.put("inProgress", inProgress);
        summary.put("overdue", overdue);
        summary.put("closed", closed);
        return summary;
    }

    public static List<Map<String, Object>> buildReports() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("id", "rp-01", "name", "整改进度周报", "period", "2026-W06", "owner", "李娜", "updatedAt", "2026-02-10 08:40", "status", "ready", "generatedToday", true));
        items.add(buildMap("id", "rp-02", "name", "风险预警日报", "period", "2026-02-10", "owner", "赵强", "updatedAt", "2026-02-10 06:20", "status", "ready", "generatedToday", true));
        items.add(buildMap("id", "rp-03", "name", "审计整改月报", "period", "2026-02", "owner", "王敏", "updatedAt", "2026-02-09 18:10", "status", "pending", "generatedToday", false));
        items.add(buildMap("id", "rp-04", "name", "专项治理报告", "period", "2026-Q1", "owner", "张伟", "updatedAt", "2026-02-08 15:30", "status", "running", "generatedToday", false));
        return items;
    }

    public static Map<String, Object> buildIntegrationStatus() {
        Map<String, Object> status = new HashMap<>();
        status.put("systems", 4);
        status.put("successRate", 96.2);
        status.put("latency", 240);
        status.put("lastSync", "2026-02-10 09:08");
        return status;
    }

    public static List<Map<String, Object>> buildIntegrations() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("id", "it-01", "name", "ERP 采购系统", "type", "数据库", "owner", "李娜", "status", "online", "lastSync", "2026-02-10 09:10"));
        items.add(buildMap("id", "it-02", "name", "预算管理系统", "type", "API", "owner", "王敏", "status", "online", "lastSync", "2026-02-10 09:05"));
        items.add(buildMap("id", "it-03", "name", "工程管理日志", "type", "日志", "owner", "赵强", "status", "warning", "lastSync", "2026-02-10 08:40"));
        items.add(buildMap("id", "it-04", "name", "企业微信", "type", "消息", "owner", "张伟", "status", "online", "lastSync", "2026-02-10 09:08"));
        return items;
    }

    public static List<Map<String, Object>> buildHooks() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("id", "hk-01", "channel", "企业微信", "endpoint", "https://qywx.example.com/webhook/xx", "status", "enabled", "lastPush", "2026-02-10 09:12"));
        items.add(buildMap("id", "hk-02", "channel", "短信网关", "endpoint", "https://sms.example.com/hooks/yy", "status", "enabled", "lastPush", "2026-02-10 08:55"));
        items.add(buildMap("id", "hk-03", "channel", "邮件", "endpoint", "smtp://mail.example.com", "status", "disabled", "lastPush", "2026-02-09 17:10"));
        return items;
    }

    public static List<Map<String, Object>> buildWarnings() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("id", "w-001", "dept", "工程部", "title", "超期整改未闭环", "level", 3, "status", "pending", "owner", "赵强", "overdueDays", 12, "dueDate", "2026-02-16"));
        items.add(buildMap("id", "w-002", "dept", "采购部", "title", "重复整改项未复核", "level", 2, "status", "pending", "owner", "陈浩", "overdueDays", 6, "dueDate", "2026-02-15"));
        items.add(buildMap("id", "w-003", "dept", "财务部", "title", "预算执行偏差", "level", 2, "status", "ack", "owner", "李娜", "overdueDays", 2, "dueDate", "2026-02-14"));
        items.add(buildMap("id", "w-004", "dept", "信息部", "title", "权限清理滞后", "level", 1, "status", "resolved", "owner", "张伟", "overdueDays", 0, "dueDate", "2026-02-12"));
        return items;
    }

    public static Map<String, Object> buildWarningSummary(List<Map<String, Object>> items) {
        long total = items.size();
        long critical = items.stream().filter(item -> Integer.valueOf(3).equals(item.get("level"))).count();
        long pending = items.stream().filter(item -> "pending".equals(item.get("status"))).count();
        long resolved = items.stream().filter(item -> "resolved".equals(item.get("status"))).count();
        Map<String, Object> summary = new HashMap<>();
        summary.put("total", total);
        summary.put("critical", critical);
        summary.put("pending", pending);
        summary.put("resolved", resolved);
        return summary;
    }

    public static Map<String, Object> buildAiSummary() {
        Map<String, Object> summary = new HashMap<>();
        summary.put("models", 4);
        summary.put("accuracy", 89.6);
        summary.put("driftIndex", 0.22);
        summary.put("lastTrained", "2026-02-08 23:10");
        return summary;
    }

    public static List<Map<String, Object>> buildAiPredictions() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("id", "p-01", "dept", "财务部", "riskScore", 18, "predictedRate", 92, "trend", "up", "owner", "李娜"));
        items.add(buildMap("id", "p-02", "dept", "审计部", "riskScore", 22, "predictedRate", 89, "trend", "flat", "owner", "王敏"));
        items.add(buildMap("id", "p-03", "dept", "工程部", "riskScore", 38, "predictedRate", 81, "trend", "down", "owner", "赵强"));
        items.add(buildMap("id", "p-04", "dept", "信息部", "riskScore", 28, "predictedRate", 86, "trend", "up", "owner", "张伟"));
        items.add(buildMap("id", "p-05", "dept", "采购部", "riskScore", 42, "predictedRate", 79, "trend", "down", "owner", "陈浩"));
        items.add(buildMap("id", "p-06", "dept", "行政部", "riskScore", 16, "predictedRate", 93, "trend", "up", "owner", "周玲"));
        return items;
    }

    public static List<Map<String, Object>> buildUsers() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("id", "u-001", "name", "管理员", "dept", "审计部", "role", "admin", "status", "active"));
        items.add(buildMap("id", "u-002", "name", "数据分析师", "dept", "数据中心", "role", "analyst", "status", "active"));
        items.add(buildMap("id", "u-003", "name", "预警专员", "dept", "整改办", "role", "operator", "status", "active"));
        items.add(buildMap("id", "u-004", "name", "访客", "dept", "综合部", "role", "viewer", "status", "inactive"));
        return items;
    }

    public static List<Map<String, Object>> buildRoles() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("id", "r-admin", "name", "管理员", "permissions", List.of("dashboard:view", "dashboard:manage", "system:manage")));
        items.add(buildMap("id", "r-analyst", "name", "分析师", "permissions", List.of("dashboard:view", "dashboard:manage", "data:manage", "report:manage")));
        items.add(buildMap("id", "r-operator", "name", "预警专员", "permissions", List.of("dashboard:view", "warning:manage", "rectification:manage")));
        items.add(buildMap("id", "r-viewer", "name", "访客", "permissions", List.of("dashboard:view")));
        return items;
    }

    public static List<Map<String, Object>> buildPermissions() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("module", "仪表盘", "code", "dashboard:view", "desc", "查看总览与图表"));
        items.add(buildMap("module", "仪表板管理", "code", "dashboard:manage", "desc", "维护仪表板模板与发布"));
        items.add(buildMap("module", "权限维护", "code", "system:access", "desc", "系统权限管理"));
        items.add(buildMap("module", "数据融合", "code", "data:fusion", "desc", "查看多源数据融合状态"));
        items.add(buildMap("module", "数据模型", "code", "data:model", "desc", "查看数据模型口径"));
        items.add(buildMap("module", "智能分析", "code", "data:manage", "desc", "访问预测与分析功能"));
        items.add(buildMap("module", "整改管理", "code", "rectification:manage", "desc", "管理整改任务与闭环"));
        items.add(buildMap("module", "自动报告", "code", "report:manage", "desc", "生成与导出报告"));
        items.add(buildMap("module", "系统集成", "code", "integration:manage", "desc", "查看系统对接状态"));
        items.add(buildMap("module", "系统参数", "code", "system:parameters", "desc", "维护系统参数"));
        items.add(buildMap("module", "用户管理", "code", "system:users", "desc", "维护账号与角色"));
        items.add(buildMap("module", "角色管理", "code", "system:roles", "desc", "维护角色权限"));
        items.add(buildMap("module", "权限配置", "code", "system:permissions", "desc", "配置权限项"));
        items.add(buildMap("module", "系统日志", "code", "system:logs", "desc", "查看登录与操作日志"));
        items.add(buildMap("module", "系统更新", "code", "system:updates", "desc", "查看更新记录"));
        items.add(buildMap("module", "公告管理", "code", "system:announcements", "desc", "发布公告"));
        return items;
    }

    public static List<Map<String, Object>> buildLoginLogs() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("id", "ll-01", "user", "管理员", "role", "管理员", "ip", "10.2.1.8", "time", "2026-02-10 09:01", "status", "success"));
        items.add(buildMap("id", "ll-02", "user", "数据分析师", "role", "分析师", "ip", "10.2.1.12", "time", "2026-02-10 08:52", "status", "success"));
        items.add(buildMap("id", "ll-03", "user", "访客", "role", "访客", "ip", "10.2.1.20", "time", "2026-02-10 08:40", "status", "failed"));
        return items;
    }

    public static List<Map<String, Object>> buildOperationLogs() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("id", "ol-01", "user", "管理员", "action", "修改系统参数阈值", "resource", "系统参数", "time", "2026-02-10 09:12"));
        items.add(buildMap("id", "ol-02", "user", "预警专员", "action", "闭环整改任务 rt-02", "resource", "整改管理", "time", "2026-02-10 08:56"));
        items.add(buildMap("id", "ol-03", "user", "分析师", "action", "生成报告 rp-01", "resource", "自动报告", "time", "2026-02-10 08:30"));
        return items;
    }

    public static List<Map<String, Object>> buildUpdates() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("id", "up-01", "version", "v0.2.0", "title", "新增多源数据融合模块", "date", "2026-02-10", "status", "done"));
        items.add(buildMap("id", "up-02", "version", "v0.2.1", "title", "新增整改管理与系统集成", "date", "2026-02-12", "status", "planned"));
        return items;
    }

    public static List<Map<String, Object>> buildAnnouncements() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("id", "an-01", "title", "本周审计整改会议通知", "publisher", "管理员", "time", "2026-02-10 08:40"));
        items.add(buildMap("id", "an-02", "title", "预警阈值调整说明", "publisher", "管理员", "time", "2026-02-09 17:20"));
        return items;
    }

    public static List<Map<String, Object>> buildDashboards() {
        List<Map<String, Object>> items = new ArrayList<>();
        items.add(buildMap("id", "db-01", "name", "整改进度总览", "category", "整改管理", "owner", "李娜", "status", "published", "shared", true, "updatedAt", "2026-02-10 09:10"));
        items.add(buildMap("id", "db-02", "name", "风险预警驾驶舱", "category", "风险预警", "owner", "赵强", "status", "published", "shared", true, "updatedAt", "2026-02-09 17:40"));
        items.add(buildMap("id", "db-03", "name", "审计重点指标", "category", "审计分析", "owner", "王敏", "status", "draft", "shared", false, "updatedAt", "2026-02-09 15:20"));
        items.add(buildMap("id", "db-04", "name", "专项治理进展", "category", "专项治理", "owner", "张伟", "status", "draft", "shared", false, "updatedAt", "2026-02-08 19:05"));
        items.add(buildMap("id", "db-05", "name", "风险排查跟踪", "category", "风险预警", "owner", "赵强", "status", "published", "shared", false, "updatedAt", "2026-02-08 10:18"));
        return items;
    }

    public static Map<String, Object> buildSystemConfigSummary() {
        Map<String, Object> summary = new HashMap<>();
        summary.put("threshold", 35);
        summary.put("syncInterval", 5);
        summary.put("reportWindow", 30);
        summary.put("alertChannels", List.of("短信", "企业微信", "邮件"));
        return summary;
    }

    private static Map<String, Object> buildMap(Object... entries) {
        Map<String, Object> map = new HashMap<>();
        for (int i = 0; i < entries.length; i += 2) {
            map.put(String.valueOf(entries[i]), entries[i + 1]);
        }
        return map;
    }
}
