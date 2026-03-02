<script setup>
import { onMounted, reactive, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { ackWarning as apiAckWarning, fetchWarningList, fetchWarningSummary, resolveWarning as apiResolveWarning } from '../../api'

const summary = reactive({ total: 0, critical: 0, pending: 0, resolved: 0 })
const list = ref([])
const loading = ref(false)
const filters = reactive({ level: '', status: '' })

const levels = [
  { label: '全部级别', value: '' },
  { label: '高', value: '3' },
  { label: '中', value: '2' },
  { label: '低', value: '1' }
]

const statuses = [
  { label: '全部状态', value: '' },
  { label: '待处理', value: 'pending' },
  { label: '已确认', value: 'ack' },
  { label: '已解决', value: 'resolved' }
]

const loadSummary = async () => {
  const payload = await fetchWarningSummary()
  Object.assign(summary, payload)
}

const loadList = async () => {
  loading.value = true
  try {
    const payload = await fetchWarningList()
    let items = payload.items ?? []
    if (filters.level) {
      items = items.filter((item) => String(item.level) === filters.level)
    }
    if (filters.status) {
      items = items.filter((item) => item.status === filters.status)
    }
    list.value = items
  } finally {
    loading.value = false
  }
}

const handleAckWarning = async (row) => {
  await apiAckWarning(row.id)
  await Promise.all([loadList(), loadSummary()])
}

const handleResolveWarning = async (row) => {
  await apiResolveWarning(row.id)
  await Promise.all([loadList(), loadSummary()])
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
        <h1>预警中心</h1>
        <p class="subtitle">高风险整改事项的集中处置</p>
      </div>
      <div class="header-actions">
        <el-button @click="refreshAll">刷新</el-button>
      </div>
    </template>

    <el-row :gutter="16" class="kpi-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-label">预警总量</div>
          <div class="stat-value">{{ summary.total }}</div>
          <div class="stat-sub">今日新增 3 项</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-label">高风险</div>
          <div class="stat-value">{{ summary.critical }}</div>
          <div class="stat-sub">需要专项治理</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-label">待处理</div>
          <div class="stat-value">{{ summary.pending }}</div>
          <div class="stat-sub">已指派负责人</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-label">已解决</div>
          <div class="stat-value">{{ summary.resolved }}</div>
          <div class="stat-sub">本周闭环</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="panel-card">
      <div class="panel-header">预警清单</div>
      <div class="filter-row">
        <el-select v-model="filters.level" placeholder="风险级别">
          <el-option v-for="item in levels" :key="item.label" :label="item.label" :value="item.value" />
        </el-select>
        <el-select v-model="filters.status" placeholder="处理状态">
          <el-option v-for="item in statuses" :key="item.label" :label="item.label" :value="item.value" />
        </el-select>
        <el-button type="primary" @click="loadList">查询</el-button>
        <el-button @click="filters.level = ''; filters.status = ''; loadList()">重置</el-button>
      </div>
      <el-table :data="list" v-loading="loading" class="table-card">
        <el-table-column prop="title" label="预警事项" />
        <el-table-column prop="dept" label="部门" width="120" />
        <el-table-column prop="owner" label="负责人" width="120" />
        <el-table-column prop="level" label="等级" width="90">
          <template #default="scope">
            <el-tag :type="scope.row.level === 3 ? 'danger' : scope.row.level === 2 ? 'warning' : 'success'">
              {{ scope.row.level === 3 ? '高' : scope.row.level === 2 ? '中' : '低' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'pending' ? 'warning' : scope.row.status === 'ack' ? 'info' : 'success'">
              {{ scope.row.status === 'pending' ? '待处理' : scope.row.status === 'ack' ? '已确认' : '已解决' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="overdueDays" label="超期天数" width="100" />
        <el-table-column prop="dueDate" label="截止日期" width="120" />
        <el-table-column label="操作" width="180">
          <template #default="scope">
            <el-button size="small" @click="handleAckWarning(scope.row)">确认</el-button>
            <el-button size="small" type="success" @click="handleResolveWarning(scope.row)">闭环</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </BaseLayout>
</template>
