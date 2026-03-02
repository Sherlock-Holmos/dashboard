<script setup>
import { ref } from 'vue'
import { useECharts } from '../../composables/useECharts'

const props = defineProps({
  departments: {
    type: Array,
    required: true
  },
  issueTypes: {
    type: Array,
    required: true
  }
})

const emit = defineEmits(['drilldown'])
const chartRef = ref(null)
const cachedHeatmapData = ref(null)

const buildHeatmapData = () => {
  if (cachedHeatmapData.value) return cachedHeatmapData.value
  const rows = props.departments.map((item) => item.name)
  const data = []
  props.issueTypes.forEach((type, x) => {
    rows.forEach((dept, y) => {
      const base = props.departments[y]?.overdue ?? 0
      const value = Math.max(0, Math.round(base + Math.random() * 6))
      data.push([x, y, value])
    })
  })
  cachedHeatmapData.value = { rows, data }
  return { rows, data }
}

const buildOption = () => {
  const { rows, data } = buildHeatmapData()
  return {
    tooltip: { position: 'top' },
    grid: { top: 20, left: 90, right: 20, bottom: 40 },
    xAxis: {
      type: 'category',
      data: props.issueTypes,
      splitArea: { show: true }
    },
    yAxis: {
      type: 'category',
      data: rows,
      splitArea: { show: true }
    },
    visualMap: {
      min: 0,
      max: 20,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: 0
    },
    series: [
      {
        name: '超期问题数',
        type: 'heatmap',
        data,
        label: { show: true },
        emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.3)' } }
      }
    ]
  }
}

useECharts(chartRef, buildOption, [() => props.departments], (chart) => {
  chart.on('click', () => emit('drilldown'))
})
</script>

<template>
  <el-card class="chart-card">
    <div class="card-header">超期热力分布</div>
    <div ref="chartRef" class="chart-box" />
  </el-card>
</template>
