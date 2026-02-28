package com.audit.cockpit.mapper;

import org.apache.ibatis.annotations.Mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.audit.cockpit.entity.Announcement;

@Mapper
public interface AnnouncementMapper extends BaseMapper<Announcement> {
}
