package com.audit.cockpit.entity;

import java.time.LocalDateTime;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;

import lombok.Data;

@Data
@TableName("data_model")
public class DataModel {
    @TableId(type = IdType.AUTO)
    private Long id;
    private String name;
    private String domain;
    private String owner;
    private LocalDateTime updatedAt;
    private String status;
}
