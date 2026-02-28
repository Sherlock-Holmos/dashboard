<script setup>
import { onMounted, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { apiFetchJson } from '../../utils/apiClient'

const users = ref([])
const roles = ref([])
const loading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const payload = await apiFetchJson('/api/system/users')
    users.value = payload.items ?? []
    const rolePayload = await apiFetchJson('/api/system/roles')
    roles.value = rolePayload.items ?? []
  } finally {
    loading.value = false
  }
}

const updateUser = async (user) => {
  await apiFetchJson('/api/system/users/update', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(user)
  })
}

onMounted(() => {
  loadData()
})
</script>

<template>
  <BaseLayout>
    <template #header>
      <div>
        <h1>用户管理</h1>
        <p class="subtitle">账号状态、角色分配与组织协作</p>
      </div>
      <div class="header-actions">
        <el-button @click="loadData">刷新</el-button>
      </div>
    </template>

    <el-card class="panel-card">
      <el-table :data="users" v-loading="loading" class="table-card">
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="dept" label="部门" width="140" />
        <el-table-column prop="role" label="角色" width="160">
          <template #default="scope">
            <el-select v-model="scope.row.role" size="small" @change="updateUser(scope.row)">
              <el-option v-for="role in roles" :key="role.id" :label="role.name" :value="role.name === '管理员' ? 'admin' : role.name === '分析师' ? 'analyst' : role.name === '预警专员' ? 'operator' : 'viewer'" />
            </el-select>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'active' ? 'success' : 'info'">
              {{ scope.row.status === 'active' ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160">
          <template #default="scope">
            <el-button size="small" @click="scope.row.status = scope.row.status === 'active' ? 'inactive' : 'active'; updateUser(scope.row)">
              {{ scope.row.status === 'active' ? '停用' : '启用' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </BaseLayout>
</template>
