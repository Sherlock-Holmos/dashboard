package com.audit.cockpit.mapper;

import org.apache.ibatis.annotations.Mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.audit.cockpit.entity.DashboardItem;

@Mapper
public interface DashboardItemMapper extends BaseMapper<DashboardItem> {
}
