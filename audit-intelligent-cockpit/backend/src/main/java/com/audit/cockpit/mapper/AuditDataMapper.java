package com.audit.cockpit.mapper;

import java.time.LocalDate;

import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.audit.cockpit.entity.AuditData;

@Mapper
public interface AuditDataMapper extends BaseMapper<AuditData> {
	@Select("SELECT COUNT(*) FROM audit_data")
	long countTotal();

	@Select("SELECT COUNT(*) FROM audit_data WHERE status = '已完成'")
	long countRectified();

	@Select("SELECT COUNT(*) FROM audit_data WHERE status <> '已完成' AND due_date < #{today}")
	long countOverdue(@Param("today") LocalDate today);

	@Select("SELECT COUNT(*) FROM audit_data WHERE status = '已完成' AND completed_date IS NOT NULL AND completed_date <= due_date")
	long countOnTime();

	@Select("SELECT COUNT(*) FROM audit_data WHERE created_at >= #{start} AND created_at < #{end}")
	long countCreatedBetween(@Param("start") LocalDate start, @Param("end") LocalDate end);

	@Select("SELECT COUNT(*) FROM audit_data WHERE status = '已完成' AND completed_date >= #{start} AND completed_date < #{end}")
	long countCompletedBetween(@Param("start") LocalDate start, @Param("end") LocalDate end);

	@Select("SELECT DISTINCT issue_type FROM audit_data")
	java.util.List<String> selectDistinctIssueTypes();
}
