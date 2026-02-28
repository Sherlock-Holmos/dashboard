<script setup>
const props = defineProps({
  kpi: {
    type: Object,
    required: true
  },
  rectifiedRate: {
    type: [String, Number],
    required: true
  },
  overdueRate: {
    type: [String, Number],
    required: true
  },
  threshold: {
    type: Number,
    required: true
  },
  alertEnabled: {
    type: Boolean,
    required: true
  }
})

const emit = defineEmits(['update:threshold', 'update:alertEnabled'])

const updateThreshold = (value) => emit('update:threshold', value)
const updateAlertEnabled = (value) => emit('update:alertEnabled', value)
</script>

<template>
  <el-row :gutter="16" class="kpi-row">
    <el-col :xs="24" :sm="12" :md="6" :lg="6">
      <el-card class="kpi-card">
        <div class="kpi-label">整改率</div>
        <div class="kpi-value">{{ rectifiedRate }}%</div>
        <el-tag type="success">实时</el-tag>
      </el-card>
    </el-col>
    <el-col :xs="24" :sm="12" :md="6" :lg="6">
      <el-card class="kpi-card">
        <div class="kpi-label">超期数</div>
        <div class="kpi-value">{{ kpi.overdue }}</div>
        <el-tag :type="kpi.overdue > threshold && alertEnabled ? 'danger' : 'info'">
          {{ kpi.overdue > threshold && alertEnabled ? '预警' : '正常' }}
        </el-tag>
      </el-card>
    </el-col>
    <el-col :xs="24" :sm="12" :md="6" :lg="6">
      <el-card class="kpi-card">
        <div class="kpi-label">按期完成率</div>
        <div class="kpi-value">{{ (kpi.onTimeRate * 100).toFixed(1) }}%</div>
        <div class="kpi-sub">超期占比 {{ overdueRate }}%</div>
      </el-card>
    </el-col>
    <el-col :xs="24" :sm="12" :md="6" :lg="6">
      <el-card class="kpi-card">
        <div class="kpi-label">预警阈值</div>
        <div class="kpi-control">
          <el-input-number :model-value="threshold" :min="5" :max="80" @update:model-value="updateThreshold" />
          <el-switch
            :model-value="alertEnabled"
            active-text="启用"
            inactive-text="停用"
            @update:model-value="updateAlertEnabled"
          />
        </div>
        <div class="kpi-sub">超过阈值自动触发预警</div>
      </el-card>
    </el-col>
  </el-row>
</template>
