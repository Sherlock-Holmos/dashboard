package com.audit.cockpit.service.impl;

import org.springframework.stereotype.Service;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.audit.cockpit.entity.Role;
import com.audit.cockpit.mapper.RoleMapper;
import com.audit.cockpit.service.RoleService;

@Service
public class RoleServiceImpl extends ServiceImpl<RoleMapper, Role> implements RoleService {
}
