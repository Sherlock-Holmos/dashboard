package com.audit.etl.model;

import java.time.LocalDateTime;

public class EtlJob {
    private String id;
    private String name;
    private String status;
    private LocalDateTime lastRun;
    private Long durationMs;

    public EtlJob() {
    }

    public EtlJob(String id, String name, String status, LocalDateTime lastRun, Long durationMs) {
        this.id = id;
        this.name = name;
        this.status = status;
        this.lastRun = lastRun;
        this.durationMs = durationMs;
    }

    public String getId() {
        return id;
    }

    public void setId(String id) {
        this.id = id;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public String getStatus() {
        return status;
    }

    public void setStatus(String status) {
        this.status = status;
    }

    public LocalDateTime getLastRun() {
        return lastRun;
    }

    public void setLastRun(LocalDateTime lastRun) {
        this.lastRun = lastRun;
    }

    public Long getDurationMs() {
        return durationMs;
    }

    public void setDurationMs(Long durationMs) {
        this.durationMs = durationMs;
    }
}
