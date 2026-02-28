USE audit_cockpit;
INSERT INTO sys_role (name, code) VALUES
	('管理员', 'ADMIN'),
	('分析师', 'ANALYST'),
	('预警专员', 'OPERATOR'),
	('访客', 'VIEWER');
INSERT INTO sys_permission (name, code) VALUES
	('仪表盘', 'dashboard:view'),
	('仪表板管理', 'dashboard:manage'),
	('系统管理', 'system:manage'),
	('数据管理', 'data:manage'),
	('数据融合', 'data:fusion'),
	('数据模型', 'data:model'),
	('报告管理', 'report:manage'),
	('预警管理', 'warning:manage'),
	('整改管理', 'rectification:manage'),
	('系统集成', 'integration:manage'),
	('系统权限管理', 'system:access'),
	('系统参数', 'system:parameters'),
	('用户管理', 'system:users'),
	('角色管理', 'system:roles'),
	('权限配置', 'system:permissions'),
	('系统日志', 'system:logs'),
	('系统更新', 'system:updates'),
	('公告管理', 'system:announcements');

INSERT INTO department (name) VALUES ('财务部'), ('审计部'), ('工程部'), ('信息部'), ('采购部'), ('行政部');

INSERT INTO sys_user (username, email, dept, password_hash, role_id, status) VALUES
	('admin', 'admin@example.com', '审计部', '$2a$10$W4rV6WbM2Vq3BPKb2E3H5eaw5jVJ7WQfZP7c3a5R1V3mE8pTqO7kK', 1, 1);

INSERT INTO system_config (config_key, config_value) VALUES
	('alert.threshold', '35'),
	('sync.interval', '5'),
	('report.window', '30'),
	('alert.channels', '短信,企业微信,邮件');

INSERT INTO data_source (name, type, owner, status, quality, row_count, last_sync) VALUES
	('ERP 采购系统', '数据库', '李娜', 'healthy', 96, 3200, NOW()),
	('审计台账', '业务系统', '张伟', 'healthy', 92, 1800, NOW()),
	('工程管理日志', '日志', '赵强', 'warning', 85, 2600, NOW()),
	('外部监管接口', 'API', '王敏', 'healthy', 94, 1400, NOW()),
	('整改文件库', '文件', '陈浩', 'warning', 81, 980, NOW());

INSERT INTO data_model (name, domain, owner, updated_at, status) VALUES
	('整改任务事实表', '整改管理', '李娜', NOW(), 'ready'),
	('风险预警指标', '预警中心', '赵强', NOW(), 'ready'),
	('审计问题维度', '审计分析', '王敏', NOW(), 'draft'),
	('部门画像模型', '数据融合', '张伟', NOW(), 'draft');

INSERT INTO dashboard_item (name, category, owner, status, shared, updated_at) VALUES
	('整改进度总览', '整改管理', '李娜', 'published', 1, NOW()),
	('风险预警驾驶舱', '风险预警', '赵强', 'published', 1, NOW()),
	('审计重点指标', '审计分析', '王敏', 'draft', 0, NOW());

INSERT INTO integration_system (name, type, owner, status, last_sync) VALUES
	('ERP 采购系统', '数据库', '李娜', 'online', NOW()),
	('预算管理系统', 'API', '王敏', 'online', NOW()),
	('工程管理日志', '日志', '赵强', 'warning', NOW()),
	('企业微信', '消息', '张伟', 'online', NOW());

INSERT INTO integration_hook (channel, endpoint, status, last_push) VALUES
	('企业微信', 'https://qywx.example.com/webhook/xx', 'enabled', NOW()),
	('短信网关', 'https://sms.example.com/hooks/yy', 'enabled', NOW()),
	('邮件', 'smtp://mail.example.com', 'disabled', NOW());

INSERT INTO update_record (version, title, release_date, status) VALUES
	('v0.2.0', '新增多源数据融合模块', CURDATE(), 'done');

INSERT INTO announcement (title, content, publisher, created_at) VALUES
	('本周审计整改会议通知', '请各部门按时参与', '管理员', NOW());

INSERT INTO login_log (user_id, role, ip, status, time) VALUES
	(1, '管理员', '10.2.1.8', 'success', NOW());
