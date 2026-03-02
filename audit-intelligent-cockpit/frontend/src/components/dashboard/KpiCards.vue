<script setup>
const props = defineProps({
  kpi: {
    type: Object,
    required: true
  },
  rectifiedRate: {
    type: [String, Number],
    required: true
  },
  overdueRate: {
    type: [String, Number],
    required: true
  },
  threshold: {
    type: Number,
    required: true
  },
  alertEnabled: {
    type: Boolean,
    required: true
  }
})

const emit = defineEmits(['update:threshold', 'update:alertEnabled'])

const updateThreshold = (value) => emit('update:threshold', value)
const updateAlertEnabled = (value) => emit('update:alertEnabled', value)
</script>

<template>
  <el-row :gutter="20" class="kpi-row">
    <el-col :xs="24" :sm="12" :md="6" :lg="6">
      <el-card class="kpi-card kpi-card-success" shadow="hover">
        <div class="kpi-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/>
          </svg>
        </div>
        <div class="kpi-content">
          <div class="kpi-label">整改率</div>
          <div class="kpi-value">{{ rectifiedRate }}%</div>
          <el-tag type="success" effect="dark" size="small">
            <span style="display: inline-flex; align-items: center; gap: 4px;">
              <svg viewBox="0 0 24 24" style="width: 12px; height: 12px;" fill="currentColor">
                <circle cx="12" cy="12" r="10"/>
              </svg>
              实时监控
            </span>
          </el-tag>
        </div>
      </el-card>
    </el-col>
    <el-col :xs="24" :sm="12" :md="6" :lg="6">
      <el-card class="kpi-card kpi-card-warning" shadow="hover">
        <div class="kpi-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
          </svg>
        </div>
        <div class="kpi-content">
          <div class="kpi-label">超期数</div>
          <div class="kpi-value">{{ kpi.overdue }}</div>
          <el-tag :type="kpi.overdue > threshold && alertEnabled ? 'danger' : 'info'" effect="dark" size="small">
            <span style="display: inline-flex; align-items: center; gap: 4px;">
              <svg v-if="kpi.overdue > threshold && alertEnabled" viewBox="0 0 24 24" style="width: 12px; height: 12px;" fill="currentColor">
                <path d="M10 2a8 8 0 00-8 8v4.697l-1.45 2.175A1 1 0 001.5 18h3.697A6.5 6.5 0 0018 13.5V8a8 8 0 00-8-8zm0 14a1 1 0 110-2 1 1 0 010 2z"/>
              </svg>
              {{ kpi.overdue > threshold && alertEnabled ? '预警中' : '正常' }}
            </span>
          </el-tag>
        </div>
      </el-card>
    </el-col>
    <el-col :xs="24" :sm="12" :md="6" :lg="6">
      <el-card class="kpi-card kpi-card-info" shadow="hover">
        <div class="kpi-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"/>
          </svg>
        </div>
        <div class="kpi-content">
          <div class="kpi-label">按期完成率</div>
          <div class="kpi-value">{{ (kpi.onTimeRate * 100).toFixed(1) }}%</div>
          <div class="kpi-sub">超期占比 {{ overdueRate }}%</div>
        </div>
      </el-card>
    </el-col>
    <el-col :xs="24" :sm="12" :md="6" :lg="6">
      <el-card class="kpi-card kpi-card-primary" shadow="hover">
        <div class="kpi-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/>
            <path d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
          </svg>
        </div>
        <div class="kpi-content">
          <div class="kpi-label">预警阈值</div>
          <div class="kpi-control">
            <el-input-number 
              :model-value="threshold" 
              :min="5" 
              :max="80" 
              size="small"
              @update:model-value="updateThreshold" 
            />
            <el-switch
              :model-value="alertEnabled"
              active-text="启用"
              inactive-text="停用"
              size="small"
              @update:model-value="updateAlertEnabled"
            />
          </div>
          <div class="kpi-sub">超过阈值自动触发预警</div>
        </div>
      </el-card>
    </el-col>
  </el-row>
</template>

<style scoped>
.kpi-card {
  position: relative;
  padding: 0 !important;
  overflow: hidden;
}

.kpi-card::after {
  content: '';
  position: absolute;
  right: -20px;
  bottom: -20px;
  width: 120px;
  height: 120px;
  border-radius: 50%;
  opacity: 0.05;
  transition: all 0.3s ease;
}

.kpi-card:hover::after {
  transform: scale(1.2);
  opacity: 0.08;
}

.kpi-card-success::after {
  background: linear-gradient(135deg, #10b981, #34d399);
}

.kpi-card-warning::after {
  background: linear-gradient(135deg, #f59e0b, #fbbf24);
}

.kpi-card-info::after {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
}

.kpi-card-primary::after {
  background: linear-gradient(135deg, #3b82f6, #60a5fa);
}

.kpi-icon {
  position: absolute;
  top: 20px;
  right: 20px;
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(10px);
  color: rgba(255, 255, 255, 0.7);
  transition: all 0.3s ease;
  z-index: 1;
}

.kpi-card:hover .kpi-icon {
  transform: scale(1.1) rotate(5deg);
  background: rgba(255, 255, 255, 0.12);
  color: rgba(255, 255, 255, 0.9);
}

.kpi-icon svg {
  width: 28px;
  height: 28px;
}

.kpi-content {
  padding: 24px;
  position: relative;
  z-index: 1;
}

.kpi-control {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 12px 0 8px;
  flex-wrap: wrap;
}

.kpi-control :deep(.el-input-number) {
  width: 120px;
}
</style>
