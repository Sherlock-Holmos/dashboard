<script setup>
const props = defineProps({
  rankingData: {
    type: Array,
    required: true
  },
  weakestDept: {
    type: Object,
    default: null
  }
})
</script>

<template>
  <el-card class="chart-card">
    <div class="card-header">部门整改排名</div>
    <el-table :data="rankingData" height="320">
      <el-table-column prop="name" label="部门" width="120" />
      <el-table-column prop="rate" label="整改率" width="120">
        <template #default="scope">
          {{ (scope.row.rate * 100).toFixed(1) }}%
        </template>
      </el-table-column>
      <el-table-column prop="overdue" label="超期" />
    </el-table>
    <div class="chart-meta">
      薄弱环节：{{ weakestDept?.name }}（{{ (weakestDept?.rate * 100).toFixed(1) }}%）
    </div>
  </el-card>
</template>
