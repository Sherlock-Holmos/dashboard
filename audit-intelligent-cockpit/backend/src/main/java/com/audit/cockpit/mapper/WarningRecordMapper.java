package com.audit.cockpit.mapper;

import org.apache.ibatis.annotations.Mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.audit.cockpit.entity.WarningRecord;

@Mapper
public interface WarningRecordMapper extends BaseMapper<WarningRecord> {
}
