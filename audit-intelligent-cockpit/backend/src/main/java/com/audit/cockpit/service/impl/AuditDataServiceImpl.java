package com.audit.cockpit.service.impl;

import org.springframework.stereotype.Service;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.audit.cockpit.entity.AuditData;
import com.audit.cockpit.mapper.AuditDataMapper;
import com.audit.cockpit.service.AuditDataService;

@Service
public class AuditDataServiceImpl extends ServiceImpl<AuditDataMapper, AuditData> implements AuditDataService {
}
