package com.audit.cockpit.service.impl;

import org.springframework.stereotype.Service;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.audit.cockpit.entity.DashboardConfig;
import com.audit.cockpit.mapper.DashboardConfigMapper;
import com.audit.cockpit.service.DashboardConfigService;

@Service
public class DashboardConfigServiceImpl extends ServiceImpl<DashboardConfigMapper, DashboardConfig> implements DashboardConfigService {
}
