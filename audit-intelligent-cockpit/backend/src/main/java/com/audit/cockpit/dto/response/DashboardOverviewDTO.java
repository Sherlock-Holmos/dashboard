package com.audit.cockpit.dto.response;

import java.util.List;

public class DashboardOverviewDTO {
    private String now;
    private String lastSync;
    private KpiDTO kpi;
    private List<DepartmentDTO> departments;
    private TrendDTO trend;
    private List<String> issueTypes;
    private double predictionError;
    private String reportText;

    public String getNow() {
        return now;
    }

    public void setNow(String now) {
        this.now = now;
    }

    public String getLastSync() {
        return lastSync;
    }

    public void setLastSync(String lastSync) {
        this.lastSync = lastSync;
    }

    public KpiDTO getKpi() {
        return kpi;
    }

    public void setKpi(KpiDTO kpi) {
        this.kpi = kpi;
    }

    public List<DepartmentDTO> getDepartments() {
        return departments;
    }

    public void setDepartments(List<DepartmentDTO> departments) {
        this.departments = departments;
    }

    public TrendDTO getTrend() {
        return trend;
    }

    public void setTrend(TrendDTO trend) {
        this.trend = trend;
    }

    public List<String> getIssueTypes() {
        return issueTypes;
    }

    public void setIssueTypes(List<String> issueTypes) {
        this.issueTypes = issueTypes;
    }

    public double getPredictionError() {
        return predictionError;
    }

    public void setPredictionError(double predictionError) {
        this.predictionError = predictionError;
    }

    public String getReportText() {
        return reportText;
    }

    public void setReportText(String reportText) {
        this.reportText = reportText;
    }
}
