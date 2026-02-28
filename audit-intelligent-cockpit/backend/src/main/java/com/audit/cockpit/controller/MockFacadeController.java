package com.audit.cockpit.controller;

import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.context.annotation.Profile;

import com.audit.cockpit.dto.response.Result;
import com.audit.cockpit.mock.MockDataProvider;

@RestController
@Profile("mock")
@RequestMapping("/api")
public class MockFacadeController {
    @GetMapping("/data-sources/overview")
    public Result<Map<String, Object>> dataSourcesOverview() {
        return Result.ok(MockDataProvider.buildDataSourcesOverview());
    }

    @GetMapping("/data-sources/list")
    public Result<Map<String, Object>> dataSourcesList() {
        return Result.ok(Map.of("items", MockDataProvider.buildDataSources()));
    }

    @GetMapping("/data-models/list")
    public Result<Map<String, Object>> dataModelsList() {
        return Result.ok(Map.of("items", MockDataProvider.buildDataModels()));
    }

    @GetMapping("/rectification/summary")
    public Result<Map<String, Object>> rectificationSummary() {
        List<Map<String, Object>> items = MockDataProvider.buildRectificationTasks();
        return Result.ok(MockDataProvider.buildRectificationSummary(items));
    }

    @GetMapping("/rectification/tasks")
    public Result<Map<String, Object>> rectificationTasks(
        @RequestParam(required = false) String status,
        @RequestParam(required = false) String dept
    ) {
        List<Map<String, Object>> items = MockDataProvider.buildRectificationTasks();
        if (status != null && !status.isBlank()) {
            items = items.stream().filter(item -> status.equals(item.get("status"))).toList();
        }
        if (dept != null && !dept.isBlank()) {
            items = items.stream().filter(item -> String.valueOf(item.get("dept")).contains(dept)).toList();
        }
        return Result.ok(Map.of("items", items));
    }

    @PostMapping("/rectification/assign")
    public Result<Map<String, Object>> rectificationAssign(@RequestBody Map<String, Object> body) {
        return Result.ok(Map.of("id", body.get("id"), "owner", body.get("owner")));
    }

    @PostMapping("/rectification/close")
    public Result<Map<String, Object>> rectificationClose(@RequestBody Map<String, Object> body) {
        return Result.ok(Map.of("id", body.get("id"), "status", "closed"));
    }

    @GetMapping("/reports/list")
    public Result<Map<String, Object>> reportsList() {
        return Result.ok(Map.of("items", MockDataProvider.buildReports()));
    }

    @PostMapping("/reports/generate")
    public Result<Map<String, Object>> reportsGenerate() {
        return Result.ok(Map.of("status", "queued"));
    }

    @GetMapping("/integration/status")
    public Result<Map<String, Object>> integrationStatus() {
        return Result.ok(MockDataProvider.buildIntegrationStatus());
    }

    @GetMapping("/integration/list")
    public Result<Map<String, Object>> integrationList() {
        return Result.ok(Map.of("items", MockDataProvider.buildIntegrations()));
    }

    @GetMapping("/integration/hooks")
    public Result<Map<String, Object>> integrationHooks() {
        return Result.ok(Map.of("items", MockDataProvider.buildHooks()));
    }

    @GetMapping("/warning/summary")
    public Result<Map<String, Object>> warningSummary() {
        List<Map<String, Object>> items = MockDataProvider.buildWarnings();
        return Result.ok(MockDataProvider.buildWarningSummary(items));
    }

    @GetMapping("/warning/list")
    public Result<Map<String, Object>> warningList() {
        return Result.ok(Map.of("items", MockDataProvider.buildWarnings()));
    }

    @PostMapping("/warning/ack")
    public Result<Map<String, Object>> warningAck(@RequestBody Map<String, Object> body) {
        return Result.ok(Map.of("id", body.get("id"), "status", "ack"));
    }

    @PostMapping("/warning/resolve")
    public Result<Map<String, Object>> warningResolve(@RequestBody Map<String, Object> body) {
        return Result.ok(Map.of("id", body.get("id"), "status", "resolved"));
    }

    @GetMapping("/ai/summary")
    public Result<Map<String, Object>> aiSummary() {
        return Result.ok(MockDataProvider.buildAiSummary());
    }

    @GetMapping("/ai/predictions")
    public Result<Map<String, Object>> aiPredictions(@RequestParam(required = false) String dept) {
        List<Map<String, Object>> items = MockDataProvider.buildAiPredictions();
        if (dept != null && !dept.isBlank()) {
            items = items.stream().filter(item -> dept.equals(item.get("dept"))).toList();
        }
        return Result.ok(Map.of("items", items));
    }

    @PostMapping("/ai/train")
    public Result<Map<String, Object>> aiTrain() {
        return Result.ok(Map.of("status", "queued"));
    }

    @GetMapping("/system/config")
    public Result<Map<String, Object>> systemConfig() {
        return Result.ok(MockDataProvider.buildSystemConfigSummary());
    }

    @PostMapping("/system/config")
    public Result<Map<String, Object>> saveSystemConfig(@RequestBody Map<String, Object> body) {
        return Result.ok(body);
    }

    @GetMapping("/system/users")
    public Result<Map<String, Object>> systemUsers() {
        return Result.ok(Map.of("items", MockDataProvider.buildUsers()));
    }

    @PostMapping("/system/users/update")
    public Result<Map<String, Object>> updateSystemUser(@RequestBody Map<String, Object> body) {
        return Result.ok(body);
    }

    @GetMapping("/system/roles")
    public Result<Map<String, Object>> systemRoles() {
        return Result.ok(Map.of("items", MockDataProvider.buildRoles()));
    }

    @GetMapping("/system/permissions")
    public Result<Map<String, Object>> systemPermissions() {
        return Result.ok(Map.of("items", MockDataProvider.buildPermissions()));
    }

    @GetMapping("/system/logins")
    public Result<Map<String, Object>> systemLogins() {
        return Result.ok(Map.of("items", MockDataProvider.buildLoginLogs()));
    }

    @GetMapping("/system/operations")
    public Result<Map<String, Object>> systemOperations() {
        return Result.ok(Map.of("items", MockDataProvider.buildOperationLogs()));
    }

    @GetMapping("/system/updates")
    public Result<Map<String, Object>> systemUpdates() {
        return Result.ok(Map.of("items", MockDataProvider.buildUpdates()));
    }

    @GetMapping("/system/announcements")
    public Result<Map<String, Object>> systemAnnouncements() {
        return Result.ok(Map.of("items", MockDataProvider.buildAnnouncements()));
    }

    @PostMapping("/system/announcements")
    public Result<Map<String, Object>> publishAnnouncement(@RequestBody Map<String, Object> body) {
        return Result.ok(body);
    }

    @GetMapping("/dashboards")
    public Result<Map<String, Object>> dashboards(
        @RequestParam(required = false) String keyword,
        @RequestParam(required = false) String status,
        @RequestParam(required = false) String owner,
        @RequestParam(required = false) String category
    ) {
        List<Map<String, Object>> items = MockDataProvider.buildDashboards();
        if (keyword != null && !keyword.isBlank()) {
            items = items.stream().filter(item -> String.valueOf(item.get("name")).contains(keyword)).toList();
        }
        if (status != null && !status.isBlank()) {
            items = items.stream().filter(item -> status.equals(item.get("status"))).toList();
        }
        if (owner != null && !owner.isBlank()) {
            items = items.stream().filter(item -> String.valueOf(item.get("owner")).contains(owner)).toList();
        }
        if (category != null && !category.isBlank()) {
            items = items.stream().filter(item -> category.equals(item.get("category"))).toList();
        }
        return Result.ok(Map.of("items", items));
    }

    @PostMapping("/dashboards")
    public Result<Map<String, Object>> createDashboard(@RequestBody Map<String, Object> body) {
        return Result.ok(Map.of("id", "db-new"));
    }

    @PostMapping("/dashboards/share")
    public Result<Map<String, Object>> shareDashboard(@RequestBody Map<String, Object> body) {
        return Result.ok(Map.of("id", body.get("id"), "shared", true));
    }

    @PostMapping("/dashboards/publish")
    public Result<Map<String, Object>> publishDashboard(@RequestBody Map<String, Object> body) {
        return Result.ok(Map.of("id", body.get("id"), "status", body.get("status")));
    }

    @PostMapping("/dashboards/copy")
    public Result<Map<String, Object>> copyDashboard(@RequestBody Map<String, Object> body) {
        return Result.ok(Map.of("id", "db-copy"));
    }

    @PostMapping("/dashboards/move")
    public Result<Map<String, Object>> moveDashboard(@RequestBody Map<String, Object> body) {
        return Result.ok(Map.of("id", body.get("id"), "category", body.get("category")));
    }

    @PostMapping("/dashboards/rename")
    public Result<Map<String, Object>> renameDashboard(@RequestBody Map<String, Object> body) {
        return Result.ok(Map.of("id", body.get("id"), "name", body.get("name")));
    }

    @PostMapping("/dashboards/delete")
    public Result<Map<String, Object>> deleteDashboard(@RequestBody Map<String, Object> body) {
        return Result.ok(Map.of("id", body.get("id"), "removed", true));
    }
}
