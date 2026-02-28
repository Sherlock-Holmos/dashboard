package com.audit.cockpit.entity;

import java.time.LocalDateTime;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;

import lombok.Data;

@Data
@TableName("dashboard_item")
public class DashboardItem {
    @TableId(type = IdType.AUTO)
    private Long id;
    private String name;
    private String category;
    private String owner;
    private String status;
    private Integer shared;
    private LocalDateTime updatedAt;
}
