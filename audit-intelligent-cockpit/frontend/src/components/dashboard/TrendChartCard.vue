<script setup>
import { ref } from 'vue'
import { useECharts } from '../../composables/useECharts'

const props = defineProps({
  trend: {
    type: Object,
    required: true
  },
  predictedCompletion: {
    type: [String, Number],
    required: true
  },
  predictionError: {
    type: [String, Number],
    required: true
  }
})

const emit = defineEmits(['drilldown'])
const chartRef = ref(null)

const buildOption = () => ({
  tooltip: { trigger: 'axis' },
  legend: { data: ['整改率(%)', '预测(%)'], top: 8 },
  grid: { left: 30, right: 30, top: 50, bottom: 30 },
  xAxis: {
    type: 'category',
    data: [...props.trend.months, '3月', '4月', '5月']
  },
  yAxis: {
    type: 'value',
    min: 60,
    max: 100
  },
  series: [
    {
      name: '整改率(%)',
      type: 'line',
      smooth: true,
      data: props.trend.actual
    },
    {
      name: '预测(%)',
      type: 'line',
      smooth: true,
      lineStyle: { type: 'dashed' },
      data: [...Array(props.trend.actual.length).fill(null), ...props.trend.forecast]
    }
  ]
})

useECharts(chartRef, buildOption, [() => props.trend], (chart) => {
  chart.on('click', () => emit('drilldown'))
})
</script>

<template>
  <el-card class="chart-card" shadow="hover">
    <template #header>
      <div class="card-header-enhanced">
        <div class="header-left">
          <div class="header-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/>
            </svg>
          </div>
          <div>
            <div class="header-title">整改趋势预测</div>
            <div class="header-subtitle">
              <span style="color: #10b981;">{{ predictedCompletion }}%</span> 预测完成率 · 
              <span style="color: #f59e0b;">±{{ predictionError }}%</span> 误差
            </div>
          </div>
        </div>
        <el-button size="small" circle @click="emit('drilldown')">
          <el-icon><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 9l-7 7-7-7"/></svg></el-icon>
        </el-button>
      </div>
    </template>
    <div ref="chartRef" class="chart-box" />
  </el-card>
</template>

<style scoped>
.card-header-enhanced {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.2), rgba(52, 211, 153, 0.2));
  display: flex;
  align-items: center;
  justify-content: center;
  color: #6ee7b7;
}

.header-icon svg {
  width: 22px;
  height: 22px;
}

.header-title {
  font-size: 16px;
  font-weight: 700;
  color: #f1f5f9;
  letter-spacing: 0.3px;
}

.header-subtitle {
  font-size: 12px;
  color: #94a3b8;
  margin-top: 2px;
  font-weight: 500;
}
</style>
