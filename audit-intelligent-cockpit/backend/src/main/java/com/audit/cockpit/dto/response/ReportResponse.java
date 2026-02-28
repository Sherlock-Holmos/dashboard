package com.audit.cockpit.dto.response;

public class ReportResponse {
    private String now;
    private String reportText;
    private double predictionError;

    public String getNow() {
        return now;
    }

    public void setNow(String now) {
        this.now = now;
    }

    public String getReportText() {
        return reportText;
    }

    public void setReportText(String reportText) {
        this.reportText = reportText;
    }

    public double getPredictionError() {
        return predictionError;
    }

    public void setPredictionError(double predictionError) {
        this.predictionError = predictionError;
    }
}
