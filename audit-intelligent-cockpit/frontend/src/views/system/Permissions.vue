<script setup>
import { onMounted, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { apiFetchJson } from '../../utils/apiClient'

const list = ref([])
const loading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const payload = await apiFetchJson('/api/system/permissions')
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
        <h1>权限配置</h1>
        <p class="subtitle">权限分级与模块访问控制</p>
      </div>
      <div class="header-actions">
        <el-button @click="loadData">刷新</el-button>
      </div>
    </template>

    <el-card class="panel-card">
      <el-table :data="list" v-loading="loading" class="table-card">
        <el-table-column prop="module" label="模块" width="160" />
        <el-table-column prop="code" label="权限编码" width="200" />
        <el-table-column prop="desc" label="说明" min-width="200" />
      </el-table>
    </el-card>
  </BaseLayout>
</template>
