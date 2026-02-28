<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { fetchDataSourceList, fetchDataSourceOverview, fetchEtlJobs, fetchEtlStatus, runEtlJob } from '../../api'

const overview = reactive({
  totalSources: 0,
  healthySources: 0,
  warningSources: 0,
  lastSync: ''
})
const list = ref([])
const loading = ref(false)
const etlStatus = reactive({ status: '', lastRun: '', nextRun: '', processed: 0, errors: 0 })
const etlJobs = ref([])
const etlLoading = ref(false)
const etlRunningJobId = ref('')
const etlError = ref('')
const etlJobErrors = reactive({})
const etlJobRetrying = ref('')
const etlLoadRetrying = ref(false)
const retryDelays = [1200, 3000]

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

const loadData = async () => {
  loading.value = true
  try {
    const payload = await fetchDataSourceOverview()
    Object.assign(overview, payload)
    const sources = await fetchDataSourceList()
    list.value = sources.items ?? []
  } finally {
    loading.value = false
  }
}

const loadEtl = async () => {
  etlLoading.value = true
  etlError.value = ''
  try {
    const status = await fetchEtlStatus()
    Object.assign(etlStatus, status)
    const jobs = await fetchEtlJobs()
    etlJobs.value = jobs.items ?? []
  } catch (error) {
    etlError.value = error.message || 'ETL 状态获取失败'
    ElMessage.error(etlError.value)
    if (!etlLoadRetrying.value) {
      etlLoadRetrying.value = true
      const delay = retryDelays[0]
      await sleep(delay)
      etlLoadRetrying.value = false
      return loadEtl()
    }
  } finally {
    etlLoading.value = false
  }
}

const runEtl = async (jobId, attempt = 0) => {
  const runningId = jobId || '__all__'
  etlRunningJobId.value = runningId
  if (jobId) {
    etlJobErrors[jobId] = ''
  }
  try {
    await runEtlJob(jobId)
    ElMessage.success('ETL 已触发运行')
    await loadEtl()
  } catch (error) {
    const message = error.message || 'ETL 触发失败'
    if (jobId) {
      etlJobErrors[jobId] = message
    } else {
      etlError.value = message
    }
    if (attempt < retryDelays.length) {
      const delay = retryDelays[attempt]
      etlJobRetrying.value = runningId
      await sleep(delay)
      etlJobRetrying.value = ''
      return runEtl(jobId, attempt + 1)
    }
    ElMessage.error(message)
  } finally {
    etlRunningJobId.value = ''
  }
}

onMounted(() => {
  loadData()
  loadEtl()
})
</script>

<template>
  <BaseLayout>
    <template #header>
      <div>
        <h1>多源数据融合</h1>
        <p class="subtitle">统一数据视图与质量监控</p>
      </div>
      <div class="header-actions">
        <el-button @click="loadData">刷新</el-button>
        <el-button @click="loadEtl">刷新ETL</el-button>
      </div>
    </template>

    <el-row :gutter="16" class="kpi-row">
      <el-col :xs="24" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card">
          <div class="stat-label">接入数据源</div>
          <div class="stat-value">{{ overview.totalSources }}</div>
          <div class="stat-sub">业务系统与外部接口</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card">
          <div class="stat-label">健康数据源</div>
          <div class="stat-value">{{ overview.healthySources }}</div>
          <div class="stat-sub">同步正常</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card">
          <div class="stat-label">风险数据源</div>
          <div class="stat-value">{{ overview.warningSources }}</div>
          <div class="stat-sub">存在延迟或异常</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6" :lg="6">
        <el-card class="stat-card">
          <div class="stat-label">最近同步</div>
          <div class="stat-value">{{ overview.lastSync }}</div>
          <div class="stat-sub">统一数据视图已更新</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="panel-card">
      <div class="panel-header">数据源清单</div>
      <el-table :data="list" v-loading="loading" class="table-card">
        <el-table-column prop="name" label="数据源" min-width="160" />
        <el-table-column prop="type" label="类型" width="120" />
        <el-table-column prop="owner" label="负责人" width="120" />
        <el-table-column prop="lastSync" label="最近同步" width="160" />
        <el-table-column prop="rows" label="同步记录" width="120" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'healthy' ? 'success' : scope.row.status === 'warning' ? 'warning' : 'danger'">
              {{ scope.row.status === 'healthy' ? '正常' : scope.row.status === 'warning' ? '延迟' : '异常' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="quality" label="质量评分" width="120">
          <template #default="scope">
            <strong>{{ scope.row.quality }}%</strong>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card class="panel-card">
      <div class="panel-header" style="display:flex; align-items:center; justify-content:space-between; gap:12px;">
        <span>ETL 运行状态</span>
        <div style="display:flex; gap:8px;">
          <el-button size="small" :loading="etlLoading" @click="loadEtl">重试加载</el-button>
          <el-button
            size="small"
            :loading="etlRunningJobId === '__all__' || etlJobRetrying === '__all__'"
            @click="runEtl()"
          >
            运行全部
          </el-button>
        </div>
      </div>
      <el-alert
        v-if="etlError"
        type="error"
        :closable="false"
        :title="etlError"
        style="margin-bottom:12px;"
      />
      <el-row :gutter="16" class="kpi-row">
        <el-col :xs="24" :sm="12" :md="6" :lg="6">
          <el-card class="stat-card">
            <div class="stat-label">状态</div>
            <div class="stat-value">{{ etlStatus.status || '未知' }}</div>
            <div class="stat-sub">最近运行：{{ etlStatus.lastRun || '-' }}</div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6" :lg="6">
          <el-card class="stat-card">
            <div class="stat-label">下次调度</div>
            <div class="stat-value">{{ etlStatus.nextRun || '-' }}</div>
            <div class="stat-sub">自动调度中</div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6" :lg="6">
          <el-card class="stat-card">
            <div class="stat-label">处理记录</div>
            <div class="stat-value">{{ etlStatus.processed }}</div>
            <div class="stat-sub">累计处理</div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :md="6" :lg="6">
          <el-card class="stat-card">
            <div class="stat-label">异常数</div>
            <div class="stat-value">{{ etlStatus.errors }}</div>
            <div class="stat-sub">待修复</div>
          </el-card>
        </el-col>
      </el-row>

      <el-table :data="etlJobs" v-loading="etlLoading" class="table-card">
        <el-table-column prop="name" label="作业" min-width="160" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'running' ? 'warning' : 'success'">
              {{ scope.row.status === 'running' ? '运行中' : '就绪' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="lastRun" label="最近运行" width="180" />
        <el-table-column prop="durationMs" label="耗时(ms)" width="120" />
        <el-table-column label="错误" min-width="160">
          <template #default="scope">
            <span v-if="etlJobErrors[scope.row.id]" style="color:#ef4444;">
              {{ etlJobErrors[scope.row.id] }}
            </span>
            <span v-else>—</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160">
          <template #default="scope">
            <el-button
              size="small"
              :loading="etlRunningJobId === scope.row.id || etlJobRetrying === scope.row.id"
              :disabled="etlRunningJobId !== ''"
              @click="runEtl(scope.row.id)"
            >
              运行
            </el-button>
            <el-button
              size="small"
              type="warning"
              :loading="etlJobRetrying === scope.row.id"
              :disabled="!etlJobErrors[scope.row.id] || etlRunningJobId !== ''"
              @click="runEtl(scope.row.id)"
            >
              重试
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </BaseLayout>
</template>
