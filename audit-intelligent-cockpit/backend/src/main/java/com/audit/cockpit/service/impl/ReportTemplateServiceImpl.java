package com.audit.cockpit.service.impl;

import org.springframework.stereotype.Service;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.audit.cockpit.entity.ReportTemplate;
import com.audit.cockpit.mapper.ReportTemplateMapper;
import com.audit.cockpit.service.ReportTemplateService;

@Service
public class ReportTemplateServiceImpl extends ServiceImpl<ReportTemplateMapper, ReportTemplate> implements ReportTemplateService {
}
