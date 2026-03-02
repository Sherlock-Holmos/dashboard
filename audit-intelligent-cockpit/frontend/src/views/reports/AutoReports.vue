<script setup>
import { onMounted, reactive, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { fetchReportList, generateReport as apiGenerateReport } from '../../api'

const summary = reactive({ total: 0, today: 0, pending: 0 })
const list = ref([])
const loading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const payload = await fetchReportList()
    list.value = payload.items ?? []
    summary.total = list.value.length
    summary.today = list.value.filter((item) => item.generatedToday).length
    summary.pending = list.value.filter((item) => item.status === 'pending').length
  } finally {
    loading.value = false
  }
}

const handleGenerateReport = async () => {
  await apiGenerateReport()
  await loadData()
}

onMounted(() => {
  loadData()
})
</script>

<template>
  <BaseLayout>
    <template #header>
      <div>
        <h1>自动化报告</h1>
        <p class="subtitle">整改统计与分析报告自动生成</p>
      </div>
      <div class="header-actions">
        <el-button type="primary" @click="handleGenerateReport">生成报告</el-button>
      </div>
    </template>

    <el-row :gutter="16" class="kpi-row">
      <el-col :xs="24" :sm="12" :md="8" :lg="8">
        <el-card class="stat-card">
          <div class="stat-label">报告总数</div>
          <div class="stat-value">{{ summary.total }}</div>
          <div class="stat-sub">历史累计</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="8" :lg="8">
        <el-card class="stat-card">
          <div class="stat-label">今日生成</div>
          <div class="stat-value">{{ summary.today }}</div>
          <div class="stat-sub">含 AI 分析</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="8" :lg="8">
        <el-card class="stat-card">
          <div class="stat-label">待生成</div>
          <div class="stat-value">{{ summary.pending }}</div>
          <div class="stat-sub">计划任务</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="panel-card">
      <div class="panel-header">报告列表</div>
      <el-table :data="list" v-loading="loading" class="table-card">
        <el-table-column prop="name" label="报告名称" min-width="180" />
        <el-table-column prop="period" label="周期" width="140" />
        <el-table-column prop="owner" label="负责人" width="120" />
        <el-table-column prop="updatedAt" label="更新时间" width="160" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'ready' ? 'success' : scope.row.status === 'pending' ? 'warning' : 'info'">
              {{ scope.row.status === 'ready' ? '已生成' : scope.row.status === 'pending' ? '排队中' : '生成中' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="140">
          <template #default="scope">
            <el-button size="small" type="primary" :disabled="scope.row.status !== 'ready'">导出</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </BaseLayout>
</template>
