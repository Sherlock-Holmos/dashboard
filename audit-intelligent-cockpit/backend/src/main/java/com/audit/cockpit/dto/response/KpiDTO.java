package com.audit.cockpit.dto.response;

public class KpiDTO {
    private long total;
    private long rectified;
    private long overdue;
    private double onTimeRate;

    public long getTotal() {
        return total;
    }

    public void setTotal(long total) {
        this.total = total;
    }

    public long getRectified() {
        return rectified;
    }

    public void setRectified(long rectified) {
        this.rectified = rectified;
    }

    public long getOverdue() {
        return overdue;
    }

    public void setOverdue(long overdue) {
        this.overdue = overdue;
    }

    public double getOnTimeRate() {
        return onTimeRate;
    }

    public void setOnTimeRate(double onTimeRate) {
        this.onTimeRate = onTimeRate;
    }
}
