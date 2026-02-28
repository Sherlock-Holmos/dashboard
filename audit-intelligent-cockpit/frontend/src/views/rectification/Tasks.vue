<script setup>
import { onMounted, reactive, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import {
  assignRectificationTask,
  closeRectificationTask,
  fetchRectificationSummary,
  fetchRectificationTasks
} from '../../api'

const summary = reactive({ total: 0, inProgress: 0, overdue: 0, closed: 0 })
const list = ref([])
const loading = ref(false)
const filters = reactive({ status: '', dept: '' })

const statuses = [
  { label: '全部状态', value: '' },
  { label: '进行中', value: 'in_progress' },
  { label: '已超期', value: 'overdue' },
  { label: '已闭环', value: 'closed' }
]

const loadData = async () => {
  loading.value = true
  try {
    const payload = await fetchRectificationSummary()
    Object.assign(summary, payload)
    const tasks = await fetchRectificationTasks({
      status: filters.status || undefined,
      dept: filters.dept || undefined
    })
    list.value = tasks.items ?? []
  } finally {
    loading.value = false
  }
}

const assignTask = async (row) => {
  await assignRectificationTask(row.id, '当前负责人')
  row.owner = '当前负责人'
}

const closeTask = async (row) => {
  await closeRectificationTask(row.id)
  row.status = 'closed'
}

onMounted(() => {
  loadData()
})
</script>

<template>
  <BaseLayout>
    <template #header>
      <div>
        <h1>审计整改管理</h1>
        <p class="subtitle">整改任务分配与闭环管理</p>
      </div>
      <div class="header-actions">
        <el-button @click="loadData">刷新</el-button>
      </div>
    </template>

    <el-row :gutter="16" class="kpi-row">
      <el-col :xs="24" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card">
          <div class="stat-label">整改任务</div>
          <div class="stat-value">{{ summary.total }}</div>
          <div class="stat-sub">全量待管控</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card">
          <div class="stat-label">进行中</div>
          <div class="stat-value">{{ summary.inProgress }}</div>
          <div class="stat-sub">持续跟进</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card">
          <div class="stat-label">已超期</div>
          <div class="stat-value">{{ summary.overdue }}</div>
          <div class="stat-sub">需重点督办</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card">
          <div class="stat-label">已闭环</div>
          <div class="stat-value">{{ summary.closed }}</div>
          <div class="stat-sub">整改完成</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="panel-card">
      <div class="panel-header">整改任务清单</div>
      <div class="filter-row">
        <el-select v-model="filters.status" placeholder="状态筛选">
          <el-option v-for="item in statuses" :key="item.value" :label="item.label" :value="item.value" />
        </el-select>
        <el-input v-model="filters.dept" placeholder="部门" clearable />
        <el-button type="primary" @click="loadData">查询</el-button>
        <el-button @click="filters.status = ''; filters.dept = ''; loadData()">重置</el-button>
      </div>
      <el-table :data="list" v-loading="loading" class="table-card">
        <el-table-column prop="title" label="整改事项" min-width="180" />
        <el-table-column prop="dept" label="部门" width="120" />
        <el-table-column prop="owner" label="责任人" width="120" />
        <el-table-column prop="dueDate" label="截止时间" width="140" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'closed' ? 'success' : scope.row.status === 'overdue' ? 'danger' : 'warning'">
              {{ scope.row.status === 'closed' ? '已闭环' : scope.row.status === 'overdue' ? '已超期' : '进行中' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="measure" label="整改措施" min-width="180" />
        <el-table-column label="操作" width="180">
          <template #default="scope">
            <el-button size="small" @click="assignTask(scope.row)">指派</el-button>
            <el-button size="small" type="success" :disabled="scope.row.status === 'closed'" @click="closeTask(scope.row)">
              闭环
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </BaseLayout>
</template>
