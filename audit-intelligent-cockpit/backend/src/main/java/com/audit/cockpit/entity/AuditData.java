package com.audit.cockpit.entity;

import java.time.LocalDate;
import java.time.LocalDateTime;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;

import lombok.Data;

@Data
@TableName("audit_data")
public class AuditData {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long departmentId;
    private String issueType;
    private String status;
    private LocalDate dueDate;
    private LocalDate completedDate;
    private String owner;
    private LocalDateTime createdAt;
}
