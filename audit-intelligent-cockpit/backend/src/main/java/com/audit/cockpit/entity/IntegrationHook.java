package com.audit.cockpit.entity;

import java.time.LocalDateTime;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;

import lombok.Data;

@Data
@TableName("integration_hook")
public class IntegrationHook {
    @TableId(type = IdType.AUTO)
    private Long id;
    private String channel;
    private String endpoint;
    private String status;
    private LocalDateTime lastPush;
}
