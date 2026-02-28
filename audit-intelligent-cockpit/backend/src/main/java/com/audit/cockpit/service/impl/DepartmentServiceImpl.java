package com.audit.cockpit.service.impl;

import org.springframework.stereotype.Service;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.audit.cockpit.entity.Department;
import com.audit.cockpit.mapper.DepartmentMapper;
import com.audit.cockpit.service.DepartmentService;

@Service
public class DepartmentServiceImpl extends ServiceImpl<DepartmentMapper, Department> implements DepartmentService {
}
