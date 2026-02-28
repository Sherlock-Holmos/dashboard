package com.audit.cockpit.service.impl;

import org.springframework.stereotype.Service;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.audit.cockpit.entity.SystemConfig;
import com.audit.cockpit.mapper.SystemConfigMapper;
import com.audit.cockpit.service.SystemConfigService;

@Service
public class SystemConfigServiceImpl extends ServiceImpl<SystemConfigMapper, SystemConfig> implements SystemConfigService {
}
