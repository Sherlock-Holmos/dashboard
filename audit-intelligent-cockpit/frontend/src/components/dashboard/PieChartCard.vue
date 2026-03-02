<script setup>
import { ref } from 'vue'
import { useECharts } from '../../composables/useECharts'

const props = defineProps({
  kpi: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['drilldown'])

const chartRef = ref(null)

const buildOption = () => ({
  tooltip: { trigger: 'item' },
  legend: { bottom: 0, left: 'center' },
  series: [
    {
      name: '整改结构',
      type: 'pie',
      radius: ['45%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
      label: { show: true, formatter: '{b}\n{d}%' },
      data: [
        { value: props.kpi.rectified, name: '已整改' },
        { value: props.kpi.total - props.kpi.rectified, name: '未完成' }
      ]
    }
  ]
})

useECharts(chartRef, buildOption, [() => props.kpi], (chart) => {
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
              <circle cx="12" cy="12" r="10"/>
              <path d="M12 2v10l7 7"/>
            </svg>
          </div>
          <div>
            <div class="header-title">整改结构</div>
            <div class="header-subtitle">实时数据分析</div>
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
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(99, 102, 241, 0.2));
  display: flex;
  align-items: center;
  justify-content: center;
  color: #60a5fa;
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
}
</style>
