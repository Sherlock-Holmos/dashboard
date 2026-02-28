<script setup>
import { onMounted, reactive, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { apiFetchJson } from '../../utils/apiClient'

const list = ref([])
const loading = ref(false)
const form = reactive({ title: '', content: '' })

const loadData = async () => {
  loading.value = true
  try {
    const payload = await apiFetchJson('/api/system/announcements')
    list.value = payload.items ?? []
  } finally {
    loading.value = false
  }
}

const publish = async () => {
  if (!form.title.trim()) return
  await apiFetchJson('/api/system/announcements', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(form)
  })
  form.title = ''
  form.content = ''
  await loadData()
}

onMounted(() => {
  loadData()
})
</script>

<template>
  <BaseLayout>
    <template #header>
      <div>
        <h1>公告管理</h1>
        <p class="subtitle">系统公告与运营通知</p>
      </div>
      <div class="header-actions">
        <el-button type="primary" @click="publish">发布公告</el-button>
      </div>
    </template>

    <el-card class="panel-card">
      <el-form label-width="80px" class="form-grid">
        <el-form-item label="标题">
          <el-input v-model="form.title" placeholder="请输入公告标题" />
        </el-form-item>
        <el-form-item label="内容">
          <el-input v-model="form.content" type="textarea" :rows="3" placeholder="请输入公告内容" />
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="panel-card">
      <div class="panel-header">公告列表</div>
      <el-table :data="list" v-loading="loading" class="table-card">
        <el-table-column prop="title" label="标题" min-width="200" />
        <el-table-column prop="publisher" label="发布人" width="140" />
        <el-table-column prop="time" label="时间" width="180" />
      </el-table>
    </el-card>
  </BaseLayout>
</template>
