package com.audit.cockpit.config;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Random;

import org.springframework.boot.CommandLineRunner;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;

import com.audit.cockpit.entity.AuditData;
import com.audit.cockpit.entity.Announcement;
import com.audit.cockpit.entity.DataModel;
import com.audit.cockpit.entity.DataSource;
import com.audit.cockpit.entity.Department;
import com.audit.cockpit.entity.Permission;
import com.audit.cockpit.entity.ReportTemplate;
import com.audit.cockpit.entity.Role;
import com.audit.cockpit.entity.RolePermission;
import com.audit.cockpit.entity.DashboardItem;
import com.audit.cockpit.entity.IntegrationHook;
import com.audit.cockpit.entity.IntegrationSystem;
import com.audit.cockpit.entity.LoginLog;
import com.audit.cockpit.entity.SystemConfig;
import com.audit.cockpit.entity.UpdateRecord;
import com.audit.cockpit.entity.User;
import com.audit.cockpit.entity.WarningRule;
import com.audit.cockpit.entity.WarningRecord;
import com.audit.cockpit.mapper.AuditDataMapper;
import com.audit.cockpit.mapper.AnnouncementMapper;
import com.audit.cockpit.mapper.DataModelMapper;
import com.audit.cockpit.mapper.DataSourceMapper;
import com.audit.cockpit.mapper.DepartmentMapper;
import com.audit.cockpit.mapper.DashboardItemMapper;
import com.audit.cockpit.mapper.IntegrationHookMapper;
import com.audit.cockpit.mapper.IntegrationSystemMapper;
import com.audit.cockpit.mapper.LoginLogMapper;
import com.audit.cockpit.mapper.PermissionMapper;
import com.audit.cockpit.mapper.ReportTemplateMapper;
import com.audit.cockpit.mapper.RoleMapper;
import com.audit.cockpit.mapper.RolePermissionMapper;
import com.audit.cockpit.mapper.SystemConfigMapper;
import com.audit.cockpit.mapper.UpdateRecordMapper;
import com.audit.cockpit.mapper.UserMapper;
import com.audit.cockpit.mapper.WarningRuleMapper;
import com.audit.cockpit.mapper.WarningRecordMapper;

@Component
public class DataSeeder implements CommandLineRunner {
    private final UserMapper userMapper;
    private final RoleMapper roleMapper;
    private final PermissionMapper permissionMapper;
    private final RolePermissionMapper rolePermissionMapper;
    private final DepartmentMapper departmentMapper;
    private final AuditDataMapper auditDataMapper;
    private final WarningRuleMapper warningRuleMapper;
    private final WarningRecordMapper warningRecordMapper;
    private final ReportTemplateMapper reportTemplateMapper;
    private final SystemConfigMapper systemConfigMapper;
    private final DataSourceMapper dataSourceMapper;
    private final DataModelMapper dataModelMapper;
    private final DashboardItemMapper dashboardItemMapper;
    private final IntegrationSystemMapper integrationSystemMapper;
    private final IntegrationHookMapper integrationHookMapper;
    private final UpdateRecordMapper updateRecordMapper;
    private final AnnouncementMapper announcementMapper;
    private final LoginLogMapper loginLogMapper;
    private final PasswordEncoder passwordEncoder;

    public DataSeeder(
        UserMapper userMapper,
        RoleMapper roleMapper,
        PermissionMapper permissionMapper,
        RolePermissionMapper rolePermissionMapper,
        DepartmentMapper departmentMapper,
        AuditDataMapper auditDataMapper,
        WarningRuleMapper warningRuleMapper,
        WarningRecordMapper warningRecordMapper,
        ReportTemplateMapper reportTemplateMapper,
        SystemConfigMapper systemConfigMapper,
        DataSourceMapper dataSourceMapper,
        DataModelMapper dataModelMapper,
        DashboardItemMapper dashboardItemMapper,
        IntegrationSystemMapper integrationSystemMapper,
        IntegrationHookMapper integrationHookMapper,
        UpdateRecordMapper updateRecordMapper,
        AnnouncementMapper announcementMapper,
        LoginLogMapper loginLogMapper,
        PasswordEncoder passwordEncoder
    ) {
        this.userMapper = userMapper;
        this.roleMapper = roleMapper;
        this.permissionMapper = permissionMapper;
        this.rolePermissionMapper = rolePermissionMapper;
        this.departmentMapper = departmentMapper;
        this.auditDataMapper = auditDataMapper;
        this.warningRuleMapper = warningRuleMapper;
        this.warningRecordMapper = warningRecordMapper;
        this.reportTemplateMapper = reportTemplateMapper;
        this.systemConfigMapper = systemConfigMapper;
        this.dataSourceMapper = dataSourceMapper;
        this.dataModelMapper = dataModelMapper;
        this.dashboardItemMapper = dashboardItemMapper;
        this.integrationSystemMapper = integrationSystemMapper;
        this.integrationHookMapper = integrationHookMapper;
        this.updateRecordMapper = updateRecordMapper;
        this.announcementMapper = announcementMapper;
        this.loginLogMapper = loginLogMapper;
        this.passwordEncoder = passwordEncoder;
    }

    @Override
    public void run(String... args) {
        if (roleMapper.selectCount(null) == 0) {
            Role admin = new Role();
            admin.setName("管理员");
            admin.setCode("ADMIN");
            admin.setCreatedAt(LocalDateTime.now());
            roleMapper.insert(admin);

            Permission dashboard = buildPermission("仪表盘", "dashboard:view");
            Permission dashboardManage = buildPermission("仪表板管理", "dashboard:manage");
            Permission system = buildPermission("系统管理", "system:manage");
            Permission data = buildPermission("数据管理", "data:manage");
            Permission dataFusion = buildPermission("数据融合", "data:fusion");
            Permission dataModel = buildPermission("数据模型", "data:model");
            Permission report = buildPermission("报告管理", "report:manage");
            Permission warning = buildPermission("预警管理", "warning:manage");
            Permission rectification = buildPermission("整改管理", "rectification:manage");
            Permission integration = buildPermission("系统集成", "integration:manage");
            Permission systemAccess = buildPermission("系统权限管理", "system:access");
            Permission systemParameters = buildPermission("系统参数", "system:parameters");
            Permission systemUsers = buildPermission("用户管理", "system:users");
            Permission systemRoles = buildPermission("角色管理", "system:roles");
            Permission systemPermissions = buildPermission("权限配置", "system:permissions");
            Permission systemLogs = buildPermission("系统日志", "system:logs");
            Permission systemUpdates = buildPermission("系统更新", "system:updates");
            Permission systemAnnouncements = buildPermission("公告管理", "system:announcements");

            for (Permission permission : List.of(
                dashboard,
                dashboardManage,
                system,
                data,
                dataFusion,
                dataModel,
                report,
                warning,
                rectification,
                integration,
                systemAccess,
                systemParameters,
                systemUsers,
                systemRoles,
                systemPermissions,
                systemLogs,
                systemUpdates,
                systemAnnouncements
            )) {
                permissionMapper.insert(permission);
            }

            for (Permission permission : List.of(
                dashboard,
                dashboardManage,
                system,
                data,
                dataFusion,
                dataModel,
                report,
                warning,
                rectification,
                integration,
                systemAccess,
                systemParameters,
                systemUsers,
                systemRoles,
                systemPermissions,
                systemLogs,
                systemUpdates,
                systemAnnouncements
            )) {
                RolePermission rp = new RolePermission();
                rp.setRoleId(admin.getId());
                rp.setPermissionId(permission.getId());
                rolePermissionMapper.insert(rp);
            }

            User user = new User();
            user.setUsername("admin");
            user.setEmail("admin@example.com");
            user.setDept("审计部");
            user.setPasswordHash(passwordEncoder.encode("admin123"));
            user.setRoleId(admin.getId());
            user.setStatus(1);
            user.setCreatedAt(LocalDateTime.now());
            userMapper.insert(user);
        }

        if (departmentMapper.selectCount(null) == 0) {
            for (String name : List.of("财务部", "审计部", "工程部", "信息部", "采购部", "行政部")) {
                Department department = new Department();
                department.setName(name);
                department.setCreatedAt(LocalDateTime.now());
                departmentMapper.insert(department);
            }
        }

        if (auditDataMapper.selectCount(null) == 0) {
            List<Department> departments = departmentMapper.selectList(null);
            Random random = new Random();
            String[] issues = {"资金管理", "制度执行", "资产管理", "采购管理", "工程管理", "信息安全"};
            String[] owners = {"王敏", "李浩", "张雨", "陈晨", "周妍"};

            for (int i = 0; i < 120; i++) {
                Department dept = departments.get(random.nextInt(departments.size()));
                AuditData audit = new AuditData();
                audit.setDepartmentId(dept.getId());
                audit.setIssueType(issues[random.nextInt(issues.length)]);
                audit.setOwner(owners[random.nextInt(owners.length)]);
                audit.setStatus(random.nextDouble() < 0.7 ? "已完成" : "整改中");
                LocalDate created = LocalDate.now().minusDays(random.nextInt(180));
                audit.setCreatedAt(created.atStartOfDay());
                LocalDate due = created.plusDays(15 + random.nextInt(30));
                audit.setDueDate(due);
                if ("已完成".equals(audit.getStatus())) {
                    audit.setCompletedDate(due.minusDays(random.nextInt(5)));
                }
                auditDataMapper.insert(audit);
            }
        }

        if (warningRuleMapper.selectCount(null) == 0) {
            WarningRule rule = new WarningRule();
            rule.setName("超期阈值");
            rule.setThreshold(30);
            rule.setEnabled(1);
            rule.setCreatedAt(LocalDateTime.now());
            warningRuleMapper.insert(rule);
        }

        if (warningRecordMapper.selectCount(null) == 0) {
            List<AuditData> audits = auditDataMapper.selectList(null);
            if (!audits.isEmpty()) {
                WarningRecord record = new WarningRecord();
                record.setAuditId(audits.get(0).getId());
                record.setRuleId(1L);
                record.setLevel("3");
                record.setMessage("超期整改未闭环");
                record.setStatus("pending");
                record.setCreatedAt(LocalDateTime.now());
                warningRecordMapper.insert(record);
            }
        }

        if (reportTemplateMapper.selectCount(null) == 0) {
            ReportTemplate template = new ReportTemplate();
            template.setName("月度整改报告");
            template.setContent("默认报告模板");
            template.setCreatedAt(LocalDateTime.now());
            reportTemplateMapper.insert(template);
        }

        if (systemConfigMapper.selectCount(null) == 0) {
            SystemConfig config = new SystemConfig();
            config.setConfigKey("alert.threshold");
            config.setConfigValue("30");
            config.setUpdatedAt(LocalDateTime.now());
            systemConfigMapper.insert(config);

            SystemConfig channels = new SystemConfig();
            channels.setConfigKey("alert.channels");
            channels.setConfigValue("短信,企业微信,邮件");
            channels.setUpdatedAt(LocalDateTime.now());
            systemConfigMapper.insert(channels);

            SystemConfig sync = new SystemConfig();
            sync.setConfigKey("sync.interval");
            sync.setConfigValue("5");
            sync.setUpdatedAt(LocalDateTime.now());
            systemConfigMapper.insert(sync);

            SystemConfig report = new SystemConfig();
            report.setConfigKey("report.window");
            report.setConfigValue("30");
            report.setUpdatedAt(LocalDateTime.now());
            systemConfigMapper.insert(report);
        }

        if (dataSourceMapper.selectCount(null) == 0) {
            dataSourceMapper.insert(buildDataSource("ERP 采购系统", "数据库", "李娜", "healthy", 96, 3200));
            dataSourceMapper.insert(buildDataSource("审计台账", "业务系统", "张伟", "healthy", 92, 1800));
            dataSourceMapper.insert(buildDataSource("工程管理日志", "日志", "赵强", "warning", 85, 2600));
            dataSourceMapper.insert(buildDataSource("外部监管接口", "API", "王敏", "healthy", 94, 1400));
            dataSourceMapper.insert(buildDataSource("整改文件库", "文件", "陈浩", "warning", 81, 980));
        }

        if (dataModelMapper.selectCount(null) == 0) {
            dataModelMapper.insert(buildDataModel("整改任务事实表", "整改管理", "李娜", "ready"));
            dataModelMapper.insert(buildDataModel("风险预警指标", "预警中心", "赵强", "ready"));
            dataModelMapper.insert(buildDataModel("审计问题维度", "审计分析", "王敏", "draft"));
            dataModelMapper.insert(buildDataModel("部门画像模型", "数据融合", "张伟", "draft"));
        }

        if (dashboardItemMapper.selectCount(null) == 0) {
            dashboardItemMapper.insert(buildDashboardItem("整改进度总览", "整改管理", "李娜", "published", 1));
            dashboardItemMapper.insert(buildDashboardItem("风险预警驾驶舱", "风险预警", "赵强", "published", 1));
            dashboardItemMapper.insert(buildDashboardItem("审计重点指标", "审计分析", "王敏", "draft", 0));
        }

        if (integrationSystemMapper.selectCount(null) == 0) {
            integrationSystemMapper.insert(buildIntegrationSystem("ERP 采购系统", "数据库", "李娜", "online"));
            integrationSystemMapper.insert(buildIntegrationSystem("预算管理系统", "API", "王敏", "online"));
            integrationSystemMapper.insert(buildIntegrationSystem("工程管理日志", "日志", "赵强", "warning"));
            integrationSystemMapper.insert(buildIntegrationSystem("企业微信", "消息", "张伟", "online"));
        }

        if (integrationHookMapper.selectCount(null) == 0) {
            integrationHookMapper.insert(buildIntegrationHook("企业微信", "https://qywx.example.com/webhook/xx", "enabled"));
            integrationHookMapper.insert(buildIntegrationHook("短信网关", "https://sms.example.com/hooks/yy", "enabled"));
            integrationHookMapper.insert(buildIntegrationHook("邮件", "smtp://mail.example.com", "disabled"));
        }

        if (updateRecordMapper.selectCount(null) == 0) {
            UpdateRecord update = new UpdateRecord();
            update.setVersion("v0.2.0");
            update.setTitle("新增多源数据融合模块");
            update.setReleaseDate(LocalDate.now().minusDays(1));
            update.setStatus("done");
            updateRecordMapper.insert(update);
        }

        if (announcementMapper.selectCount(null) == 0) {
            Announcement announcement = new Announcement();
            announcement.setTitle("本周审计整改会议通知");
            announcement.setContent("请各部门按时参与");
            announcement.setPublisher("管理员");
            announcement.setCreatedAt(LocalDateTime.now());
            announcementMapper.insert(announcement);
        }

        if (loginLogMapper.selectCount(null) == 0) {
            LoginLog log = new LoginLog();
            log.setUserId(1L);
            log.setRole("管理员");
            log.setIp("10.2.1.8");
            log.setStatus("success");
            log.setTime(LocalDateTime.now().minusHours(1));
            loginLogMapper.insert(log);
        }
    }

    private Permission buildPermission(String name, String code) {
        Permission permission = new Permission();
        permission.setName(name);
        permission.setCode(code);
        permission.setCreatedAt(LocalDateTime.now());
        return permission;
    }

    private DataSource buildDataSource(String name, String type, String owner, String status, int quality, int rows) {
        DataSource source = new DataSource();
        source.setName(name);
        source.setType(type);
        source.setOwner(owner);
        source.setStatus(status);
        source.setQuality(quality);
        source.setRows(rows);
        source.setLastSync(LocalDateTime.now().minusMinutes(10));
        return source;
    }

    private DataModel buildDataModel(String name, String domain, String owner, String status) {
        DataModel model = new DataModel();
        model.setName(name);
        model.setDomain(domain);
        model.setOwner(owner);
        model.setStatus(status);
        model.setUpdatedAt(LocalDateTime.now().minusDays(1));
        return model;
    }

    private DashboardItem buildDashboardItem(String name, String category, String owner, String status, int shared) {
        DashboardItem item = new DashboardItem();
        item.setName(name);
        item.setCategory(category);
        item.setOwner(owner);
        item.setStatus(status);
        item.setShared(shared);
        item.setUpdatedAt(LocalDateTime.now().minusHours(4));
        return item;
    }

    private IntegrationSystem buildIntegrationSystem(String name, String type, String owner, String status) {
        IntegrationSystem system = new IntegrationSystem();
        system.setName(name);
        system.setType(type);
        system.setOwner(owner);
        system.setStatus(status);
        system.setLastSync(LocalDateTime.now().minusMinutes(15));
        return system;
    }

    private IntegrationHook buildIntegrationHook(String channel, String endpoint, String status) {
        IntegrationHook hook = new IntegrationHook();
        hook.setChannel(channel);
        hook.setEndpoint(endpoint);
        hook.setStatus(status);
        hook.setLastPush(LocalDateTime.now().minusMinutes(30));
        return hook;
    }
}
