<script setup>
import { onMounted, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { apiFetchJson } from '../../utils/apiClient'

const roles = ref([])
const permissions = ref([])
const loading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const rolePayload = await apiFetchJson('/api/system/roles')
    roles.value = rolePayload.items ?? []
    const permissionPayload = await apiFetchJson('/api/system/permissions')
    permissions.value = permissionPayload.items ?? []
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
        <h1>系统权限管理</h1>
        <p class="subtitle">角色权限矩阵与访问控制</p>
      </div>
      <div class="header-actions">
        <el-button @click="loadData">刷新</el-button>
      </div>
    </template>

    <el-card class="panel-card">
      <div class="panel-header">角色权限矩阵</div>
      <el-table :data="roles" v-loading="loading" class="table-card">
        <el-table-column prop="name" label="角色" width="140" />
        <el-table-column prop="permissions" label="权限">
          <template #default="scope">
            <el-tag v-for="item in scope.row.permissions" :key="item" class="permission-tag">{{ item }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card class="panel-card">
      <div class="panel-header">权限目录</div>
      <el-table :data="permissions" v-loading="loading" class="table-card">
        <el-table-column prop="module" label="模块" width="160" />
        <el-table-column prop="code" label="权限编码" width="200" />
        <el-table-column prop="desc" label="说明" min-width="200" />
      </el-table>
    </el-card>
  </BaseLayout>
</template>
