<script setup>
import { onMounted, reactive, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import {
  fetchSystemConfig,
  fetchSystemRoles,
  fetchSystemUsers,
  updateSystemConfig,
  updateSystemUser
} from '../../api'

const config = reactive({
  threshold: 30,
  syncInterval: 5,
  reportWindow: 30,
  alertChannels: []
})

const users = ref([])
const roles = ref([])
const loading = ref(false)

const channelOptions = ['短信', '企业微信', '邮件', '短信网关']

const loadConfig = async () => {
  const payload = await fetchSystemConfig()
  Object.assign(config, payload)
}

const loadUsers = async () => {
  const payload = await fetchSystemUsers()
  users.value = payload.items ?? []
}

const loadRoles = async () => {
  const payload = await fetchSystemRoles()
  roles.value = payload.items ?? []
}

const saveConfig = async () => {
  await updateSystemConfig(config)
}

const updateUser = async (user) => {
  await updateSystemUser({ id: user.id, role: user.role, status: user.status })
}

const refreshAll = async () => {
  loading.value = true
  try {
    await Promise.all([loadConfig(), loadUsers(), loadRoles()])
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  refreshAll()
})
</script>

<template>
  <BaseLayout>
    <template #header>
      <div>
        <h1>系统设置</h1>
        <p class="subtitle">规则阈值、人员权限与运行参数</p>
      </div>
      <div class="header-actions">
        <el-button @click="refreshAll">刷新</el-button>
        <el-button type="primary" @click="saveConfig">保存配置</el-button>
      </div>
    </template>

    <el-tabs class="panel-card">
      <el-tab-pane label="运行参数">
        <el-form label-width="120px" class="form-grid">
          <el-form-item label="预警阈值">
            <el-input-number v-model="config.threshold" :min="5" :max="80" />
          </el-form-item>
          <el-form-item label="同步间隔(秒)">
            <el-input-number v-model="config.syncInterval" :min="2" :max="30" />
          </el-form-item>
          <el-form-item label="报告窗口(天)">
            <el-input-number v-model="config.reportWindow" :min="7" :max="90" />
          </el-form-item>
          <el-form-item label="预警渠道">
            <el-checkbox-group v-model="config.alertChannels">
              <el-checkbox v-for="item in channelOptions" :key="item" :label="item">{{ item }}</el-checkbox>
            </el-checkbox-group>
          </el-form-item>
        </el-form>
      </el-tab-pane>

      <el-tab-pane label="用户管理">
        <el-table :data="users" v-loading="loading" class="table-card">
          <el-table-column prop="name" label="姓名" width="120" />
          <el-table-column prop="dept" label="部门" width="140" />
          <el-table-column prop="role" label="角色" width="140">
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
          <el-table-column label="操作" width="140">
            <template #default="scope">
              <el-button size="small" @click="scope.row.status = scope.row.status === 'active' ? 'inactive' : 'active'; updateUser(scope.row)">
                {{ scope.row.status === 'active' ? '停用' : '启用' }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="角色权限">
        <el-table :data="roles" v-loading="loading" class="table-card">
          <el-table-column prop="name" label="角色" width="140" />
          <el-table-column prop="permissions" label="权限">
            <template #default="scope">
              <el-tag v-for="item in scope.row.permissions" :key="item" class="permission-tag">{{ item }}</el-tag>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>
  </BaseLayout>
</template>
