package com.audit.cockpit.mapper;

import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.audit.cockpit.entity.User;

@Mapper
public interface UserMapper extends BaseMapper<User> {
    @Select("SELECT id, username, email, dept, password_hash, role_id, status, created_at FROM sys_user WHERE username = #{username} LIMIT 1")
    User findByUsername(@Param("username") String username);
}
