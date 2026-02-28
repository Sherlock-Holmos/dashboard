package com.audit.cockpit.entity;

import java.time.LocalDate;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;

import lombok.Data;

@Data
@TableName("update_record")
public class UpdateRecord {
    @TableId(type = IdType.AUTO)
    private Long id;
    private String version;
    private String title;
    private LocalDate releaseDate;
    private String status;
}
