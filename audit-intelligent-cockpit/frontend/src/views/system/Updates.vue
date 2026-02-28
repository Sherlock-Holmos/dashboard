<script setup>
import { onMounted, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { apiFetchJson } from '../../utils/apiClient'

const list = ref([])
const loading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const payload = await apiFetchJson('/api/system/updates')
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
        <h1>系统更新</h1>
        <p class="subtitle">版本发布与变更记录</p>
      </div>
      <div class="header-actions">
        <el-button @click="loadData">刷新</el-button>
      </div>
    </template>

    <el-card class="panel-card">
      <el-table :data="list" v-loading="loading" class="table-card">
        <el-table-column prop="version" label="版本" width="120" />
        <el-table-column prop="title" label="更新内容" min-width="220" />
        <el-table-column prop="date" label="发布时间" width="160" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'done' ? 'success' : 'warning'">
              {{ scope.row.status === 'done' ? '已发布' : '计划中' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </BaseLayout>
</template>
