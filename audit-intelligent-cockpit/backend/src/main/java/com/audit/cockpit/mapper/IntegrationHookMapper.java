package com.audit.cockpit.mapper;

import org.apache.ibatis.annotations.Mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.audit.cockpit.entity.IntegrationHook;

@Mapper
public interface IntegrationHookMapper extends BaseMapper<IntegrationHook> {
}
