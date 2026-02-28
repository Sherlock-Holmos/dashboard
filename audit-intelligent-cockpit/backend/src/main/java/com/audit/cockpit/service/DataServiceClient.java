package com.audit.cockpit.service;

import java.util.Collections;
import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

@Service
public class DataServiceClient {
    private final RestTemplate restTemplate;
    private final String baseUrl;

    public DataServiceClient(RestTemplate restTemplate, @Value("${data-service.base-url}") String baseUrl) {
        this.restTemplate = restTemplate;
        this.baseUrl = baseUrl;
    }

    public Object fetchStatus() {
        Map<String, Object> payload = restTemplate.getForObject(baseUrl + "/api/etl/status", Map.class);
        return unwrapData(payload);
    }

    public Map<String, Object> fetchJobs() {
        Map<String, Object> payload = restTemplate.getForObject(baseUrl + "/api/etl/jobs", Map.class);
        Object data = unwrapData(payload);
        if (data instanceof Map<?, ?> map) {
            return castMap(map);
        }
        return Collections.emptyMap();
    }

    public Map<String, Object> runJob(String jobId) {
        String path = jobId == null || jobId.isBlank()
            ? "/api/etl/run"
            : "/api/etl/jobs/" + jobId + "/run";
        Map<String, Object> payload = restTemplate.postForObject(baseUrl + path, null, Map.class);
        Object data = unwrapData(payload);
        if (data instanceof Map<?, ?> map) {
            return castMap(map);
        }
        return Collections.emptyMap();
    }

    private Object unwrapData(Map<String, Object> payload) {
        if (payload == null) {
            return Collections.emptyMap();
        }
        Object success = payload.get("success");
        if (success instanceof Boolean && !(Boolean) success) {
            Object message = payload.get("message");
            throw new IllegalStateException(message != null ? String.valueOf(message) : "Data service failed");
        }
        if (payload.containsKey("data")) {
            return payload.get("data");
        }
        return payload;
    }

    @SuppressWarnings("unchecked")
    private Map<String, Object> castMap(Map<?, ?> input) {
        return (Map<String, Object>) input;
    }
}
