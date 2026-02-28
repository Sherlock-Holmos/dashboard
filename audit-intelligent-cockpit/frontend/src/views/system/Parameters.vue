<script setup>
import { onMounted, reactive, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { apiFetchJson } from '../../utils/apiClient'

const config = reactive({
  threshold: 30,
  syncInterval: 5,
  reportWindow: 30,
  alertChannels: []
})
const loading = ref(false)
const channelOptions = ['短信', '企业微信', '邮件', '短信网关']

const loadConfig = async () => {
  const payload = await apiFetchJson('/api/system/config')
  Object.assign(config, payload)
}

const saveConfig = async () => {
  loading.value = true
  try {
    await apiFetchJson('/api/system/config', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config)
    })
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadConfig()
})
</script>

<template>
  <BaseLayout>
    <template #header>
      <div>
        <h1>系统参数</h1>
        <p class="subtitle">阈值策略、同步频率与预警渠道</p>
      </div>
      <div class="header-actions">
        <el-button @click="loadConfig">刷新</el-button>
        <el-button type="primary" :loading="loading" @click="saveConfig">保存参数</el-button>
      </div>
    </template>

    <el-card class="panel-card">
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
    </el-card>
  </BaseLayout>
</template>
