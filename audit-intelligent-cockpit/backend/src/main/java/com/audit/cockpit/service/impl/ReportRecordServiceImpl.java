package com.audit.cockpit.service.impl;

import org.springframework.stereotype.Service;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.audit.cockpit.entity.ReportRecord;
import com.audit.cockpit.mapper.ReportRecordMapper;
import com.audit.cockpit.service.ReportRecordService;

@Service
public class ReportRecordServiceImpl extends ServiceImpl<ReportRecordMapper, ReportRecord> implements ReportRecordService {
}
