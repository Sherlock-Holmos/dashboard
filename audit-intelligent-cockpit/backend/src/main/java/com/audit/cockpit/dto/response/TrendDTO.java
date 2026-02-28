package com.audit.cockpit.dto.response;

import java.util.List;

public class TrendDTO {
    private List<String> months;
    private List<Double> actual;
    private List<Double> forecast;

    public List<String> getMonths() {
        return months;
    }

    public void setMonths(List<String> months) {
        this.months = months;
    }

    public List<Double> getActual() {
        return actual;
    }

    public void setActual(List<Double> actual) {
        this.actual = actual;
    }

    public List<Double> getForecast() {
        return forecast;
    }

    public void setForecast(List<Double> forecast) {
        this.forecast = forecast;
    }
}
