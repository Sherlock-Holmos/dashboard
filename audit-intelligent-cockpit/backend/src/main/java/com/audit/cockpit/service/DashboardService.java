package com.audit.cockpit.service;

import com.audit.cockpit.dto.response.DashboardOverviewDTO;
import com.audit.cockpit.dto.response.DetailResponse;
import com.audit.cockpit.dto.response.ReportResponse;

public interface DashboardService {
	DashboardOverviewDTO getOverview();

	DashboardOverviewDTO refresh();

	ReportResponse generateReport();

	DetailResponse getDetail(String topic);
}
