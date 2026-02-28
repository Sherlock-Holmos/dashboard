package com.audit.cockpit.mapper;

import org.apache.ibatis.annotations.Mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.audit.cockpit.entity.Department;

@Mapper
public interface DepartmentMapper extends BaseMapper<Department> {
}
