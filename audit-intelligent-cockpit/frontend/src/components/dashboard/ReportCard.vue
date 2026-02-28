<script setup>
import { formatDateTime } from '../../utils/date'

const props = defineProps({
  reportText: {
    type: String,
    required: true
  },
  now: {
    type: Date,
    required: true
  }
})
</script>

<template>
  <el-card class="chart-card">
    <div class="card-header">AI周期性分析报告</div>
    <div class="report">
      <p>{{ reportText }}</p>
      <div class="report-footer">生成时间：{{ formatDateTime(now) }}</div>
    </div>
  </el-card>
</template>
