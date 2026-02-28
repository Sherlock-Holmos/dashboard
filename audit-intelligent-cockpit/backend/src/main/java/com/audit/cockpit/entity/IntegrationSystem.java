package com.audit.cockpit.entity;

import java.time.LocalDateTime;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;

import lombok.Data;

@Data
@TableName("integration_system")
public class IntegrationSystem {
    @TableId(type = IdType.AUTO)
    private Long id;
    private String name;
    private String type;
    private String owner;
    private String status;
    private LocalDateTime lastSync;
}
