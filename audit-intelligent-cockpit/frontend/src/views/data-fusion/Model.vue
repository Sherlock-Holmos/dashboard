<script setup>
import { onMounted, reactive, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { apiFetchJson } from '../../utils/apiClient'

const summary = reactive({ total: 0, ready: 0, draft: 0 })
const list = ref([])
const loading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const payload = await apiFetchJson('/api/data-models/list')
    list.value = payload.items ?? []
    summary.total = list.value.length
    summary.ready = list.value.filter((item) => item.status === 'ready').length
    summary.draft = list.value.filter((item) => item.status !== 'ready').length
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
        <h1>数据模型</h1>
        <p class="subtitle">数据融合标准模型与指标口径</p>
      </div>
      <div class="header-actions">
        <el-button @click="loadData">刷新</el-button>
      </div>
    </template>

    <el-row :gutter="16" class="kpi-row">
      <el-col :xs="24" :sm="12" :md="8" :lg="8">
        <el-card class="stat-card">
          <div class="stat-label">模型总数</div>
          <div class="stat-value">{{ summary.total }}</div>
          <div class="stat-sub">指标口径统一</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="8" :lg="8">
        <el-card class="stat-card">
          <div class="stat-label">已发布</div>
          <div class="stat-value">{{ summary.ready }}</div>
          <div class="stat-sub">可直接调用</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="8" :lg="8">
        <el-card class="stat-card">
          <div class="stat-label">草稿</div>
          <div class="stat-value">{{ summary.draft }}</div>
          <div class="stat-sub">待评审</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="panel-card">
      <div class="panel-header">模型列表</div>
      <el-table :data="list" v-loading="loading" class="table-card">
        <el-table-column prop="name" label="模型" min-width="180" />
        <el-table-column prop="domain" label="领域" width="140" />
        <el-table-column prop="owner" label="负责人" width="120" />
        <el-table-column prop="updatedAt" label="更新时间" width="160" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'ready' ? 'success' : 'warning'">
              {{ scope.row.status === 'ready' ? '已发布' : '草稿' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </BaseLayout>
</template>
