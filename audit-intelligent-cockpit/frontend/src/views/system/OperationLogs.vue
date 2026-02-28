<script setup>
import { onMounted, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { apiFetchJson } from '../../utils/apiClient'

const list = ref([])
const loading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const payload = await apiFetchJson('/api/system/operations')
    list.value = payload.items ?? []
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
        <h1>操作日志</h1>
        <p class="subtitle">关键操作与变更追踪</p>
      </div>
      <div class="header-actions">
        <el-button @click="loadData">刷新</el-button>
      </div>
    </template>

    <el-card class="panel-card">
      <el-table :data="list" v-loading="loading" class="table-card">
        <el-table-column prop="user" label="用户" width="120" />
        <el-table-column prop="action" label="动作" min-width="200" />
        <el-table-column prop="resource" label="对象" width="160" />
        <el-table-column prop="time" label="时间" width="180" />
      </el-table>
    </el-card>
  </BaseLayout>
</template>
