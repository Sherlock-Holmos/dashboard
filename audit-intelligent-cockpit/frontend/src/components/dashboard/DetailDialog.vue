<script setup>
import { computed } from 'vue'

const props = defineProps({
  modelValue: {
    type: Boolean,
    required: true
  },
  title: {
    type: String,
    required: true
  },
  items: {
    type: Array,
    required: true
  }
})

const emit = defineEmits(['update:modelValue'])

const visible = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value)
})
</script>

<template>
  <el-dialog v-model="visible" title="整改明细" width="70%">
    <template #header>
      <div class="dialog-title">{{ title }}</div>
    </template>
    <el-table :data="items">
      <el-table-column prop="id" label="编号" width="140" />
      <el-table-column prop="dept" label="部门" width="120" />
      <el-table-column prop="issue" label="问题" />
      <el-table-column prop="status" label="状态" width="100" />
      <el-table-column prop="overdueDays" label="超期天数" width="100" />
      <el-table-column prop="owner" label="责任人" width="100" />
      <el-table-column prop="dueDate" label="截止日期" width="120" />
    </el-table>
  </el-dialog>
</template>
