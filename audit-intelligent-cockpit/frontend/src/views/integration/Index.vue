<script setup>
import { onMounted, reactive, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { apiFetchJson } from '../../utils/apiClient'

const summary = reactive({ systems: 0, successRate: 0, latency: 0, lastSync: '' })
const list = ref([])
const hooks = ref([])
const loading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const payload = await apiFetchJson('/api/integration/status')
    Object.assign(summary, payload)
    const integrations = await apiFetchJson('/api/integration/list')
    list.value = integrations.items ?? []
    const hookPayload = await apiFetchJson('/api/integration/hooks')
    hooks.value = hookPayload.items ?? []
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<template>
  <BaseLayout>
    <template #header>
      <div>
        <h1>系统集成</h1>
        <p class="subtitle">API 接入与通知通道监控</p>
      </div>
      <div class="header-actions">
        <el-button @click="loadData">刷新</el-button>
      </div>
    </template>

    <el-row :gutter="16" class="kpi-row">
      <el-col :xs="24" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card">
          <div class="stat-label">接入系统</div>
          <div class="stat-value">{{ summary.systems }}</div>
          <div class="stat-sub">已完成授权</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card">
          <div class="stat-label">API 成功率</div>
          <div class="stat-value">{{ summary.successRate }}%</div>
          <div class="stat-sub">近 24 小时</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card">
          <div class="stat-label">平均延迟</div>
          <div class="stat-value">{{ summary.latency }}ms</div>
          <div class="stat-sub">消息推送</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card">
          <div class="stat-label">最近同步</div>
          <div class="stat-value">{{ summary.lastSync }}</div>
          <div class="stat-sub">全链路监控</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="panel-card">
      <div class="panel-header">系统对接状态</div>
      <el-table :data="list" v-loading="loading" class="table-card">
        <el-table-column prop="name" label="系统" min-width="160" />
        <el-table-column prop="type" label="类型" width="140" />
        <el-table-column prop="owner" label="负责人" width="120" />
        <el-table-column prop="lastSync" label="最近同步" width="160" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'online' ? 'success' : scope.row.status === 'warning' ? 'warning' : 'danger'">
              {{ scope.row.status === 'online' ? '在线' : scope.row.status === 'warning' ? '异常' : '离线' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card class="panel-card">
      <div class="panel-header">通知通道</div>
      <el-table :data="hooks" v-loading="loading" class="table-card">
        <el-table-column prop="channel" label="通道" width="140" />
        <el-table-column prop="endpoint" label="地址" min-width="200" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'enabled' ? 'success' : 'info'">
              {{ scope.row.status === 'enabled' ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="lastPush" label="最近推送" width="160" />
      </el-table>
    </el-card>
  </BaseLayout>
</template>
