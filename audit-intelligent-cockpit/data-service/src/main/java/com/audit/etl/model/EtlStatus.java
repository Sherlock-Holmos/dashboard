package com.audit.etl.model;

import java.time.LocalDateTime;

public class EtlStatus {
    private String status;
    private LocalDateTime lastRun;
    private LocalDateTime nextRun;
    private long processed;
    private long errors;

    public EtlStatus() {
    }

    public EtlStatus(String status, LocalDateTime lastRun, LocalDateTime nextRun, long processed, long errors) {
        this.status = status;
        this.lastRun = lastRun;
        this.nextRun = nextRun;
        this.processed = processed;
        this.errors = errors;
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

    public LocalDateTime getNextRun() {
        return nextRun;
    }

    public void setNextRun(LocalDateTime nextRun) {
        this.nextRun = nextRun;
    }

    public long getProcessed() {
        return processed;
    }

    public void setProcessed(long processed) {
        this.processed = processed;
    }

    public long getErrors() {
        return errors;
    }

    public void setErrors(long errors) {
        this.errors = errors;
    }
}
