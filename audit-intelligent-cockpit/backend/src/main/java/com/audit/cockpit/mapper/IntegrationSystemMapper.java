package com.audit.cockpit.mapper;

import org.apache.ibatis.annotations.Mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.audit.cockpit.entity.IntegrationSystem;

@Mapper
public interface IntegrationSystemMapper extends BaseMapper<IntegrationSystem> {
}
