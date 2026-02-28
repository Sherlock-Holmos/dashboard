package com.audit.cockpit.config;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.context.annotation.Configuration;

@Configuration
@MapperScan("com.audit.cockpit.mapper")
public class MybatisPlusConfig {
}
