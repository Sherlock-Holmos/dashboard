package com.audit.cockpit.service.impl;

import org.springframework.stereotype.Service;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.audit.cockpit.entity.AIConfig;
import com.audit.cockpit.mapper.AIConfigMapper;
import com.audit.cockpit.service.AIConfigService;

@Service
public class AIConfigServiceImpl extends ServiceImpl<AIConfigMapper, AIConfig> implements AIConfigService {
}
