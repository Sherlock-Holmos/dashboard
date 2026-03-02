import { onBeforeUnmount, onMounted, watch } from 'vue'
import * as echarts from 'echarts/core'
import { LineChart, PieChart, HeatmapChart } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
  VisualMapComponent,
  TitleComponent
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

echarts.use([
  LineChart,
  PieChart,
  HeatmapChart,
  GridComponent,
  TooltipComponent,
  LegendComponent,
  VisualMapComponent,
  TitleComponent,
  CanvasRenderer
])

export const useECharts = (elRef, buildOption, watchSources = [], onReady) => {
  let chart
  let resizeTimer

  const init = () => {
    if (!elRef.value) return
    chart = echarts.init(elRef.value)
    chart.setOption(buildOption())
    if (onReady) {
      onReady(chart)
    }
  }

  const resize = () => {
    clearTimeout(resizeTimer)
    resizeTimer = setTimeout(() => chart?.resize(), 200)
  }

  onMounted(() => {
    init()
    window.addEventListener('resize', resize)
  })

  onBeforeUnmount(() => {
    window.removeEventListener('resize', resize)
    clearTimeout(resizeTimer)
    chart?.dispose()
  })

  if (watchSources.length) {
    watch(watchSources, () => {
      chart?.setOption(buildOption())
    })
  }

  return {
    getChart: () => chart
  }
}
