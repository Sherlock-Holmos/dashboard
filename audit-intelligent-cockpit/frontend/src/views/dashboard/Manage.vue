<script setup>
import { onMounted, reactive, ref } from 'vue'
import BaseLayout from '../../layouts/BaseLayout.vue'
import { apiFetchJson } from '../../utils/apiClient'

const list = ref([])
const loading = ref(false)
const filters = reactive({ keyword: '', status: '', owner: '', category: '' })

const statusOptions = [
  { label: '全部状态', value: '' },
  { label: '草稿', value: 'draft' },
  { label: '已发布', value: 'published' }
]

const categories = ['整改管理', '审计分析', '风险预警', '专项治理']

const createVisible = ref(false)
const renameVisible = ref(false)
const moveVisible = ref(false)
const activeRow = ref(null)

const createForm = reactive({ name: '', category: '', owner: '', description: '' })
const renameForm = reactive({ name: '' })
const moveForm = reactive({ category: '' })

const resetFilters = () => {
  filters.keyword = ''
  filters.status = ''
  filters.owner = ''
  filters.category = ''
}

const loadData = async () => {
  loading.value = true
  try {
    const query = new URLSearchParams()
    if (filters.keyword) query.set('keyword', filters.keyword)
    if (filters.status) query.set('status', filters.status)
    if (filters.owner) query.set('owner', filters.owner)
    if (filters.category) query.set('category', filters.category)
    const payload = await apiFetchJson(`/api/dashboards?${query.toString()}`)
    list.value = payload.items ?? []
  } finally {
    loading.value = false
  }
}

const openCreate = () => {
  createForm.name = ''
  createForm.category = ''
  createForm.owner = ''
  createForm.description = ''
  createVisible.value = true
}

const createDashboard = async () => {
  await apiFetchJson('/api/dashboards', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(createForm)
  })
  createVisible.value = false
  await loadData()
}

const shareDashboard = async (row) => {
  await apiFetchJson('/api/dashboards/share', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id: row.id })
  })
  row.shared = true
}

const togglePublish = async (row) => {
  const nextStatus = row.status === 'published' ? 'draft' : 'published'
  await apiFetchJson('/api/dashboards/publish', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id: row.id, status: nextStatus })
  })
  row.status = nextStatus
}

const copyDashboard = async (row) => {
  await apiFetchJson('/api/dashboards/copy', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id: row.id })
  })
  await loadData()
}

const openRename = (row) => {
  activeRow.value = row
  renameForm.name = row.name
  renameVisible.value = true
}

const renameDashboard = async () => {
  if (!activeRow.value) return
  await apiFetchJson('/api/dashboards/rename', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id: activeRow.value.id, name: renameForm.name })
  })
  activeRow.value.name = renameForm.name
  renameVisible.value = false
}

const openMove = (row) => {
  activeRow.value = row
  moveForm.category = row.category
  moveVisible.value = true
}

const moveDashboard = async () => {
  if (!activeRow.value) return
  await apiFetchJson('/api/dashboards/move', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id: activeRow.value.id, category: moveForm.category })
  })
  activeRow.value.category = moveForm.category
  moveVisible.value = false
}

const deleteDashboard = async (row) => {
  if (!window.confirm(`确认删除仪表板「${row.name}」吗？`)) return
  await apiFetchJson('/api/dashboards/delete', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id: row.id })
  })
  list.value = list.value.filter((item) => item.id !== row.id)
}

onMounted(() => {
  loadData()
})
</script>

<template>
  <BaseLayout>
    <template #header>
      <div>
        <h1>仪表板管理</h1>
        <p class="subtitle">模板化配置、共享发布与版本维护</p>
      </div>
      <div class="header-actions">
        <el-button @click="loadData">刷新</el-button>
        <el-button type="primary" @click="openCreate">新建仪表板</el-button>
      </div>
    </template>

    <el-card class="panel-card">
      <div class="panel-header">仪表板清单</div>
      <div class="filter-row">
        <el-input v-model="filters.keyword" placeholder="关键字" clearable />
        <el-select v-model="filters.status" placeholder="状态">
          <el-option v-for="item in statusOptions" :key="item.value" :label="item.label" :value="item.value" />
        </el-select>
        <el-select v-model="filters.category" placeholder="业务域">
          <el-option v-for="item in categories" :key="item" :label="item" :value="item" />
        </el-select>
        <el-input v-model="filters.owner" placeholder="负责人" clearable />
        <el-button type="primary" @click="loadData">查询</el-button>
        <el-button @click="resetFilters(); loadData()">重置</el-button>
      </div>
      <el-table :data="list" v-loading="loading" class="table-card">
        <el-table-column prop="name" label="名称" min-width="180" />
        <el-table-column prop="category" label="业务域" width="120" />
        <el-table-column prop="owner" label="负责人" width="120" />
        <el-table-column prop="updatedAt" label="最近更新" width="160" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'published' ? 'success' : 'info'">
              {{ scope.row.status === 'published' ? '已发布' : '草稿' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="shared" label="共享" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.shared ? 'success' : 'warning'">
              {{ scope.row.shared ? '已共享' : '未共享' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" min-width="240">
          <template #default="scope">
            <el-button size="small" @click="shareDashboard(scope.row)">共享</el-button>
            <el-button size="small" type="success" @click="togglePublish(scope.row)">
              {{ scope.row.status === 'published' ? '下线' : '发布' }}
            </el-button>
            <el-dropdown>
              <el-button size="small" type="primary">
                更多
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item @click="copyDashboard(scope.row)">复制</el-dropdown-item>
                  <el-dropdown-item @click="openRename(scope.row)">重命名</el-dropdown-item>
                  <el-dropdown-item @click="openMove(scope.row)">移动</el-dropdown-item>
                  <el-dropdown-item @click="deleteDashboard(scope.row)">删除</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="createVisible" title="新建仪表板" width="520px">
      <el-form label-width="90px">
        <el-form-item label="名称">
          <el-input v-model="createForm.name" placeholder="输入仪表板名称" />
        </el-form-item>
        <el-form-item label="业务域">
          <el-select v-model="createForm.category" placeholder="选择业务域">
            <el-option v-for="item in categories" :key="item" :label="item" :value="item" />
          </el-select>
        </el-form-item>
        <el-form-item label="负责人">
          <el-input v-model="createForm.owner" placeholder="输入负责人" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="createForm.description" type="textarea" rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" @click="createDashboard">确认创建</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="renameVisible" title="重命名" width="420px">
      <el-form label-width="80px">
        <el-form-item label="名称">
          <el-input v-model="renameForm.name" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="renameVisible = false">取消</el-button>
        <el-button type="primary" @click="renameDashboard">确认</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="moveVisible" title="移动仪表板" width="420px">
      <el-form label-width="80px">
        <el-form-item label="业务域">
          <el-select v-model="moveForm.category" placeholder="选择业务域">
            <el-option v-for="item in categories" :key="item" :label="item" :value="item" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="moveVisible = false">取消</el-button>
        <el-button type="primary" @click="moveDashboard">确认</el-button>
      </template>
    </el-dialog>
  </BaseLayout>
</template>
