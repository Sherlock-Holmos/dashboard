<script setup>
import { onMounted, reactive, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { apiFetchJson } from '../../utils/apiClient'

const summary = reactive({
  models: 0,
  accuracy: 0,
  driftIndex: 0,
  lastTrained: ''
})

const filters = reactive({
  dept: '',
  range: []
})

const list = ref([])
const loading = ref(false)

const departments = ['财务部', '审计部', '工程部', '信息部', '采购部', '行政部']

const loadSummary = async () => {
  const payload = await apiFetchJson('/api/ai/summary')
  Object.assign(summary, payload)
}

const loadList = async () => {
  loading.value = true
  try {
    const query = new URLSearchParams()
    if (filters.dept) query.set('dept', filters.dept)
    const payload = await apiFetchJson(`/api/ai/predictions?${query.toString()}`)
    list.value = payload.items ?? []
  } finally {
    loading.value = false
  }
}

const trainModel = async () => {
  await apiFetchJson('/api/ai/train', { method: 'POST' })
  await loadSummary()
}

const refreshAll = async () => {
  await Promise.all([loadSummary(), loadList()])
}

onMounted(() => {
  refreshAll()
})
</script>

<template>
  <BaseLayout>
    <template #header>
      <div>
        <h1>智能分析</h1>
        <p class="subtitle">预测模型表现与整改趋势评估</p>
      </div>
      <div class="header-actions">
        <el-button @click="refreshAll">刷新数据</el-button>
        <el-button type="primary" @click="trainModel">启动训练</el-button>
      </div>
    </template>

    <el-row :gutter="16" class="kpi-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-label">在线模型</div>
          <div class="stat-value">{{ summary.models }}</div>
          <div class="stat-sub">已启用预测服务</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-label">平均准确率</div>
          <div class="stat-value">{{ summary.accuracy }}%</div>
          <div class="stat-sub">过去30天</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-label">漂移指数</div>
          <div class="stat-value">{{ summary.driftIndex }}</div>
          <div class="stat-sub">低于 0.35 视为健康</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-label">最近训练</div>
          <div class="stat-value">{{ summary.lastTrained }}</div>
          <div class="stat-sub">自动训练计划已启用</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="panel-card">
      <div class="panel-header">整改预测列表</div>
      <div class="filter-row">
        <el-select v-model="filters.dept" placeholder="选择部门" clearable>
          <el-option v-for="item in departments" :key="item" :label="item" :value="item" />
        </el-select>
        <el-date-picker v-model="filters.range" type="daterange" range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期" />
        <el-button type="primary" @click="loadList">查询</el-button>
        <el-button @click="filters.dept = ''; filters.range = []; loadList()">重置</el-button>
      </div>
      <el-table :data="list" v-loading="loading" class="table-card">
        <el-table-column prop="dept" label="部门" width="140" />
        <el-table-column prop="owner" label="负责人" width="120" />
        <el-table-column prop="predictedRate" label="预测整改率" width="140">
          <template #default="scope">
            <strong>{{ scope.row.predictedRate }}%</strong>
          </template>
        </el-table-column>
        <el-table-column prop="riskScore" label="风险评分" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.riskScore > 40 ? 'danger' : scope.row.riskScore > 25 ? 'warning' : 'success'">
              {{ scope.row.riskScore }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="trend" label="趋势" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.trend === 'down' ? 'danger' : scope.row.trend === 'flat' ? 'info' : 'success'">
              {{ scope.row.trend === 'down' ? '下降' : scope.row.trend === 'flat' ? '持平' : '上升' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="建议">
          <template #default="scope">
            {{ scope.row.riskScore > 35 ? '建议重点跟进' : '保持监控' }}
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </BaseLayout>
</template>
