<script setup>
import BaseLayout from '../layouts/BaseLayout.vue'
import KpiCards from '../components/dashboard/KpiCards.vue'
import PieChartCard from '../components/dashboard/PieChartCard.vue'
import TrendChartCard from '../components/dashboard/TrendChartCard.vue'
import HeatmapChartCard from '../components/dashboard/HeatmapChartCard.vue'
import DepartmentRankingCard from '../components/dashboard/DepartmentRankingCard.vue'
import ReportCard from '../components/dashboard/ReportCard.vue'
import DetailDialog from '../components/dashboard/DetailDialog.vue'
import { useDashboardData } from '../composables/useDashboardData'
import { formatDateTime } from '../utils/date'

const {
  now,
  lastSync,
  kpi,
  threshold,
  alertEnabled,
  departments,
  trend,
  issueTypes,
  predictionError,
  detailVisible,
  detailTitle,
  detailItems,
  reportText,
  rectifiedRate,
  overdueRate,
  weakestDept,
  rankingData,
  predictedCompletion,
  refreshData,
  generateReport,
  openDetail
} = useDashboardData()
</script>

<template>
  <BaseLayout>
    <template #header>
      <div>
        <h1>审计整改智能驾驶舱</h1>
        <p class="subtitle">多源数据融合 · 实时监控 · 智能预警</p>
      </div>
      <div class="header-actions">
        <div class="sync">
          <span>最近同步：</span>
          <strong>{{ formatDateTime(lastSync) }}</strong>
        </div>
        <el-button type="primary" @click="refreshData">手动同步</el-button>
        <el-button type="success" @click="generateReport">AI生成报告</el-button>
      </div>
    </template>

    <KpiCards
      :kpi="kpi"
      :rectified-rate="rectifiedRate"
      :overdue-rate="overdueRate"
      v-model:threshold="threshold"
      v-model:alertEnabled="alertEnabled"
    />

    <el-row :gutter="16" class="charts-row">
      <el-col :xs="24" :sm="24" :md="8" :lg="8">
        <PieChartCard :kpi="kpi" @drilldown="openDetail('整改结构钻取')" />
      </el-col>
      <el-col :xs="24" :sm="24" :md="16" :lg="16">
        <TrendChartCard
          :trend="trend"
          :predicted-completion="predictedCompletion"
          :prediction-error="predictionError"
          @drilldown="openDetail('整改趋势钻取')"
        />
      </el-col>
    </el-row>

    <el-row :gutter="16" class="charts-row">
      <el-col :xs="24" :sm="24" :md="14" :lg="14">
        <HeatmapChartCard
          :departments="departments"
          :issue-types="issueTypes"
          @drilldown="openDetail('超期热力钻取')"
        />
      </el-col>
      <el-col :xs="24" :sm="24" :md="10" :lg="10">
        <DepartmentRankingCard :ranking-data="rankingData" :weakest-dept="weakestDept" />
      </el-col>
    </el-row>

    <el-row :gutter="16" class="report-row">
      <el-col :span="24">
        <ReportCard :report-text="reportText" :now="now" />
      </el-col>
    </el-row>
  </BaseLayout>

  <DetailDialog v-model="detailVisible" :title="detailTitle" :items="detailItems" />
</template>
