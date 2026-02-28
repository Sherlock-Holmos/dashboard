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
  <el-card class="chart-card">
    <div class="card-header">整改趋势预测</div>
    <div class="chart-meta">
      预测完成率 {{ predictedCompletion }}%，误差 {{ predictionError }}%
    </div>
    <div ref="chartRef" class="chart-box" />
  </el-card>
</template>
