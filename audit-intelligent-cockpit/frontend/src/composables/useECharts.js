import { onBeforeUnmount, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

export const useECharts = (elRef, buildOption, watchSources = [], onReady) => {
  let chart

  const init = () => {
    if (!elRef.value) return
    chart = echarts.init(elRef.value)
    chart.setOption(buildOption())
    if (onReady) {
      onReady(chart)
    }
  }

  const resize = () => chart?.resize()

  onMounted(() => {
    init()
    window.addEventListener('resize', resize)
  })

  onBeforeUnmount(() => {
    window.removeEventListener('resize', resize)
    chart?.dispose()
  })

  if (watchSources.length) {
    watch(watchSources, () => {
      chart?.setOption(buildOption())
    }, { deep: true })
  }

  return {
    getChart: () => chart
  }
}
