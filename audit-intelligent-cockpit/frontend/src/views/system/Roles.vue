<script setup>
import { onMounted, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { apiFetchJson } from '../../utils/apiClient'

const roles = ref([])
const loading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const payload = await apiFetchJson('/api/system/roles')
    roles.value = payload.items ?? []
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
        <h1>角色管理</h1>
        <p class="subtitle">角色权限集与能力边界</p>
      </div>
      <div class="header-actions">
        <el-button @click="loadData">刷新</el-button>
      </div>
    </template>

    <el-card class="panel-card">
      <el-table :data="roles" v-loading="loading" class="table-card">
        <el-table-column prop="name" label="角色" width="140" />
        <el-table-column prop="permissions" label="权限">
          <template #default="scope">
            <el-tag v-for="item in scope.row.permissions" :key="item" class="permission-tag">{{ item }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </BaseLayout>
</template>
