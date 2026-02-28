package com.audit.cockpit.config;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.core.StreamReadConstraints;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Primary;
import org.springframework.http.converter.json.Jackson2ObjectMapperBuilder;

/**
 * Jackson安全配置
 * 用于缓解CVE-2025-XXXX (jackson-core async parser vulnerability)
 * 通过设置流读取约束来防止DoS攻击
 */
@Configuration
public class JacksonSecurityConfig {

    /**
     * 配置ObjectMapper with security constraints
     * 防止通过超长数字、深度嵌套等方式进行DoS攻击
     */
    @Bean
    @Primary
    public ObjectMapper objectMapper(Jackson2ObjectMapperBuilder builder) {
        ObjectMapper mapper = builder
                .createXmlMapper(false)
                .build();

        // 配置流读取约束以缓解jackson-core CVE
        StreamReadConstraints constraints = StreamReadConstraints.builder()
                // 限制数字长度为1000字符（默认值，显式设置以确保安全）
                .maxNumberLength(1000)
                // 限制字符串长度为5MB（防止内存耗尽）
                .maxStringLength(5_000_000)
                // 限制嵌套深度为1000层（默认值，防止栈溢出）
                .maxNestingDepth(1000)
                .build();

        mapper.getFactory().setStreamReadConstraints(constraints);

        return mapper;
    }
}
