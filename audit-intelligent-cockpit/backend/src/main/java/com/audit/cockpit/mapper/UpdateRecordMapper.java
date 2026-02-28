package com.audit.cockpit.mapper;

import org.apache.ibatis.annotations.Mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.audit.cockpit.entity.UpdateRecord;

@Mapper
public interface UpdateRecordMapper extends BaseMapper<UpdateRecord> {
}
