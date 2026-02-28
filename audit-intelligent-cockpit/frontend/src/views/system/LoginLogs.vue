<script setup>
import { onMounted, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { apiFetchJson } from '../../utils/apiClient'

const list = ref([])
const loading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const payload = await apiFetchJson('/api/system/logins')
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
        <h1>登录日志</h1>
        <p class="subtitle">账号登录记录与安全审计</p>
      </div>
      <div class="header-actions">
        <el-button @click="loadData">刷新</el-button>
      </div>
    </template>

    <el-card class="panel-card">
      <el-table :data="list" v-loading="loading" class="table-card">
        <el-table-column prop="user" label="用户" width="120" />
        <el-table-column prop="role" label="角色" width="120" />
        <el-table-column prop="ip" label="IP 地址" width="160" />
        <el-table-column prop="time" label="时间" width="180" />
        <el-table-column prop="status" label="结果" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'success' ? 'success' : 'danger'">
              {{ scope.row.status === 'success' ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </BaseLayout>
</template>
