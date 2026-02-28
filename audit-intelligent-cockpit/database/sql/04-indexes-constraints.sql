USE audit_cockpit;

SET @ddl := (
	SELECT IF(
		EXISTS(
			SELECT 1 FROM information_schema.statistics
			WHERE table_schema = DATABASE() AND table_name = 'audit_data' AND index_name = 'idx_audit_department'
		),
		'DROP INDEX idx_audit_department ON audit_data',
		'SELECT 1'
	)
);
PREPARE stmt FROM @ddl; EXECUTE stmt; DEALLOCATE PREPARE stmt;

SET @ddl := (
	SELECT IF(
		EXISTS(
			SELECT 1 FROM information_schema.statistics
			WHERE table_schema = DATABASE() AND table_name = 'audit_data' AND index_name = 'idx_audit_status'
		),
		'DROP INDEX idx_audit_status ON audit_data',
		'SELECT 1'
	)
);
PREPARE stmt FROM @ddl; EXECUTE stmt; DEALLOCATE PREPARE stmt;

SET @ddl := (
	SELECT IF(
		EXISTS(
			SELECT 1 FROM information_schema.statistics
			WHERE table_schema = DATABASE() AND table_name = 'sys_user' AND index_name = 'idx_user_username'
		),
		'DROP INDEX idx_user_username ON sys_user',
		'SELECT 1'
	)
);
PREPARE stmt FROM @ddl; EXECUTE stmt; DEALLOCATE PREPARE stmt;

CREATE INDEX idx_audit_department ON audit_data(department_id);
CREATE INDEX idx_audit_status ON audit_data(status);
CREATE INDEX idx_user_username ON sys_user(username);
