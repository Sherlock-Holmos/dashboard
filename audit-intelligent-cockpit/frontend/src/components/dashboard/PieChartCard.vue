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
  <el-card class="chart-card">
    <div class="card-header">整改结构</div>
    <div ref="chartRef" class="chart-box" />
  </el-card>
</template>
