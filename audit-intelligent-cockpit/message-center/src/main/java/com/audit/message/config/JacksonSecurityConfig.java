package com.audit.message.config;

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

    @Bean
    @Primary
    public ObjectMapper objectMapper(Jackson2ObjectMapperBuilder builder) {
        ObjectMapper mapper = builder
                .createXmlMapper(false)
                .build();

        StreamReadConstraints constraints = StreamReadConstraints.builder()
                .maxNumberLength(1000)
                .maxStringLength(5_000_000)
                .maxNestingDepth(1000)
                .build();

        mapper.getFactory().setStreamReadConstraints(constraints);

        return mapper;
    }
}
