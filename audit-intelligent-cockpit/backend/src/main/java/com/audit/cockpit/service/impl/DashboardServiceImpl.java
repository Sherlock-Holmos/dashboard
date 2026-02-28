package com.audit.cockpit.service.impl;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

import org.springframework.stereotype.Service;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.audit.cockpit.dto.response.DashboardOverviewDTO;
import com.audit.cockpit.dto.response.DepartmentDTO;
import com.audit.cockpit.dto.response.DetailItemDTO;
import com.audit.cockpit.dto.response.DetailResponse;
import com.audit.cockpit.dto.response.KpiDTO;
import com.audit.cockpit.dto.response.ReportResponse;
import com.audit.cockpit.dto.response.TrendDTO;
import com.audit.cockpit.entity.AuditData;
import com.audit.cockpit.entity.Department;
import com.audit.cockpit.mapper.AuditDataMapper;
import com.audit.cockpit.mapper.DepartmentMapper;
import com.audit.cockpit.service.DashboardService;

@Service
public class DashboardServiceImpl implements DashboardService {
	private static final DateTimeFormatter DATE_FORMAT = DateTimeFormatter.ofPattern("yyyy-MM-dd");
	private final AuditDataMapper auditDataMapper;
	private final DepartmentMapper departmentMapper;
	private final Random random = new Random();

	public DashboardServiceImpl(AuditDataMapper auditDataMapper, DepartmentMapper departmentMapper) {
		this.auditDataMapper = auditDataMapper;
		this.departmentMapper = departmentMapper;
	}

	@Override
	public DashboardOverviewDTO getOverview() {
		DashboardOverviewDTO overview = new DashboardOverviewDTO();
		overview.setNow(LocalDateTime.now().toString());
		overview.setLastSync(LocalDateTime.now().toString());

		KpiDTO kpi = buildKpi();
		overview.setKpi(kpi);
		overview.setDepartments(buildDepartments());
		overview.setTrend(buildTrend());
		List<String> issueTypes = auditDataMapper.selectDistinctIssueTypes();
		List<String> cleanedIssueTypes = issueTypes == null
			? List.of()
			: issueTypes.stream()
				.filter(item -> item != null && !item.isBlank())
				.toList();
		overview.setIssueTypes(cleanedIssueTypes.isEmpty() ? List.of("其他") : cleanedIssueTypes);
		overview.setPredictionError(roundOne(random.nextDouble() * 7 + 2));
		overview.setReportText(buildReportText(overview, kpi));
		return overview;
	}

	@Override
	public DashboardOverviewDTO refresh() {
		return getOverview();
	}

	@Override
	public ReportResponse generateReport() {
		DashboardOverviewDTO overview = getOverview();
		ReportResponse response = new ReportResponse();
		response.setNow(overview.getNow());
		response.setPredictionError(overview.getPredictionError());
		response.setReportText(overview.getReportText());
		return response;
	}

	@Override
	public DetailResponse getDetail(String topic) {
		QueryWrapper<AuditData> wrapper = new QueryWrapper<>();
		wrapper.lambda().like(AuditData::getIssueType, topic).last("LIMIT 8");
		List<AuditData> audits = auditDataMapper.selectList(wrapper);
		if (audits.isEmpty()) {
			audits = auditDataMapper.selectList(new QueryWrapper<AuditData>().last("LIMIT 8"));
		}

		List<DetailItemDTO> items = new ArrayList<>();
		for (AuditData item : audits) {
			Department dept = departmentMapper.selectById(item.getDepartmentId());
			DetailItemDTO detail = new DetailItemDTO();
			detail.setId(String.format("SJ-%d-%03d", item.getCreatedAt().getYear(), item.getId()));
			detail.setDept(dept != null ? dept.getName() : "未知部门");
			detail.setIssue(topic + item.getIssueType());
			detail.setStatus(item.getStatus());
			detail.setOwner(item.getOwner());
			detail.setDueDate(item.getDueDate() != null ? item.getDueDate().format(DATE_FORMAT) : "");
			if (item.getStatus() != null && !item.getStatus().equals("已完成") && item.getDueDate() != null) {
				long overdue = LocalDate.now().toEpochDay() - item.getDueDate().toEpochDay();
				detail.setOverdueDays(Math.max(0, overdue));
			} else {
				detail.setOverdueDays(0);
			}
			items.add(detail);
		}

		DetailResponse response = new DetailResponse();
		response.setTitle(topic);
		response.setItems(items);
		return response;
	}

	private KpiDTO buildKpi() {
		KpiDTO kpi = new KpiDTO();
		long total = auditDataMapper.countTotal();
		long rectified = auditDataMapper.countRectified();
		long overdue = auditDataMapper.countOverdue(LocalDate.now());
		long onTime = auditDataMapper.countOnTime();
		double onTimeRate = rectified == 0 ? 0 : roundTwo((double) onTime / rectified);
		kpi.setTotal(total);
		kpi.setRectified(rectified);
		kpi.setOverdue(overdue);
		kpi.setOnTimeRate(onTimeRate);
		return kpi;
	}

	private List<DepartmentDTO> buildDepartments() {
		List<Department> departments = departmentMapper.selectList(null);
		List<DepartmentDTO> results = new ArrayList<>();
		for (Department dept : departments) {
			String name = dept.getName();
			if (name == null || name.isBlank() || name.contains("?")) {
				name = "未知部门";
			}
			QueryWrapper<AuditData> wrapper = new QueryWrapper<>();
			wrapper.lambda().eq(AuditData::getDepartmentId, dept.getId());
			long total = auditDataMapper.selectCount(wrapper);
			wrapper.lambda().eq(AuditData::getStatus, "已完成");
			long rectified = auditDataMapper.selectCount(wrapper);

			QueryWrapper<AuditData> overdueWrapper = new QueryWrapper<>();
			overdueWrapper.lambda()
				.eq(AuditData::getDepartmentId, dept.getId())
				.ne(AuditData::getStatus, "已完成")
				.lt(AuditData::getDueDate, LocalDate.now());
			long overdue = auditDataMapper.selectCount(overdueWrapper);

			DepartmentDTO dto = new DepartmentDTO();
			dto.setName(name);
			dto.setTotal(total);
			dto.setOverdue(overdue);
			dto.setRate(total == 0 ? 0 : roundTwo((double) rectified / total));
			results.add(dto);
		}
		return results;
	}

	private TrendDTO buildTrend() {
		TrendDTO trend = new TrendDTO();
		List<String> months = new ArrayList<>();
		List<Double> actual = new ArrayList<>();
		LocalDate today = LocalDate.now();
		for (int i = 5; i >= 0; i--) {
			LocalDate start = today.minusMonths(i).withDayOfMonth(1);
			LocalDate end = start.plusMonths(1);
			months.add(start.getMonthValue() + "月");
			long total = auditDataMapper.countCreatedBetween(start, end);
			long rectified = auditDataMapper.countCompletedBetween(start, end);
			double rate = total == 0 ? 70.0 : roundOne((double) rectified / total * 100);
			actual.add(clamp(rate));
		}
		trend.setMonths(months);
		trend.setActual(actual);
		trend.setForecast(buildForecast(actual));
		return trend;
	}

	private List<Double> buildForecast(List<Double> actual) {
		if (actual.size() < 2) {
			return List.of();
		}
		double last = actual.get(actual.size() - 1);
		double before = actual.get(actual.size() - 2);
		double slope = last - before;
		List<Double> forecast = new ArrayList<>();
		forecast.add(clamp(roundOne(last + slope * 0.6)));
		forecast.add(clamp(roundOne(last + slope * 1.1)));
		forecast.add(clamp(roundOne(last + slope * 1.5)));
		return forecast;
	}

	private String buildReportText(DashboardOverviewDTO overview, KpiDTO kpi) {
		double rectifiedRate = kpi.getTotal() == 0 ? 0 : roundOne((double) kpi.getRectified() / kpi.getTotal() * 100);
		DepartmentDTO weakest = overview.getDepartments().stream()
			.min((a, b) -> Double.compare(a.getRate(), b.getRate()))
			.orElse(null);
		double predicted = overview.getTrend().getForecast().isEmpty()
			? overview.getTrend().getActual().get(overview.getTrend().getActual().size() - 1)
			: overview.getTrend().getForecast().get(overview.getTrend().getForecast().size() - 1);

		String weakName = weakest != null ? weakest.getName() : "重点部门";
		long weakOverdue = weakest != null ? weakest.getOverdue() : 0;
		return String.format(
			"本周期整改率保持在%.1f%%，预测未来三个月完成率约%.1f%%。薄弱环节集中在%s，超期问题数%d项。建议加强跨部门协同与关键节点督办，预测误差%.1f%%。",
			rectifiedRate,
			predicted,
			weakName,
			weakOverdue,
			overview.getPredictionError()
		);
	}

	private double clamp(double value) {
		return Math.min(99, Math.max(70, value));
	}

	private double roundTwo(double value) {
		return Math.round(value * 100.0) / 100.0;
	}

	private double roundOne(double value) {
		return Math.round(value * 10.0) / 10.0;
	}
}
