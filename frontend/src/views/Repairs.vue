<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-select v-model="filter.status" placeholder="状态" clearable style="width: 140px" @change="load">
        <el-option label="待处理" value="pending" /><el-option label="已派单" value="assigned" /><el-option label="处理中" value="processing" /><el-option label="已完成" value="completed" />
      </el-select>
      <el-button type="primary" @click="dialogVisible = true" :icon="Plus">报修登记</el-button>
    </el-row>
    <el-table :data="repairs" border v-loading="loading">
      <el-table-column prop="order_no" label="工单号" width="150" />
      <el-table-column prop="house.owner_name" label="业主" />
      <el-table-column prop="category" label="类型" width="100" />
      <el-table-column prop="description" label="描述" show-overflow-tooltip />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }"><el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag></template>
      </el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" type="primary" size="small" @click="assign(row)">派单</el-button>
          <el-button v-if="row.status === 'assigned'" type="warning" size="small" @click="start(row)">开始</el-button>
          <el-button v-if="row.status === 'processing'" type="success" size="small" @click="complete(row)">完成</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-dialog v-model="dialogVisible" title="报修登记" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="小区"><el-select v-model="form.community_id" style="width: 100%"><el-option v-for="c in communities" :key="c.id" :label="c.name" :value="c.id" /></el-select></el-form-item>
        <el-form-item label="房屋"><el-select v-model="form.house_id" style="width: 100%"><el-option v-for="h in houseList" :key="h.id" :label="h.room_no + ' - ' + h.owner_name" :value="h.id" /></el-select></el-form-item>
        <el-form-item label="类型"><el-input v-model="form.category" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" /></el-form-item>
        <el-form-item label="联系人"><el-input v-model="form.reporter_name" /></el-form-item>
        <el-form-item label="电话"><el-input v-model="form.reporter_phone" /></el-form-item>
      </el-form>
      <template #footer><el-button @click="dialogVisible = false">取消</el-button><el-button type="primary" @click="submit">提交</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import request from '../api/request.js'

const loading = ref(false)
const repairs = ref([])
const communities = ref([])
const houseList = ref([])
const users = ref([])
const filter = ref({ status: '' })
const dialogVisible = ref(false)
const form = ref({ community_id: '', house_id: '', category: '', description: '', reporter_name: '', reporter_phone: '' })

function statusLabel(s) { return { pending: '待处理', assigned: '已派单', processing: '处理中', completed: '已完成', closed: '已关闭' }[s] || s }
function statusType(s) { return { pending: 'danger', assigned: 'warning', processing: 'primary', completed: 'success', closed: 'info' }[s] || '' }

async function load() {
  loading.value = true
  const params = {}
  if (filter.value.status) params.status = filter.value.status
  repairs.value = await request.get('/repairs', { params })
  loading.value = false
}

async function submit() {
  await request.post('/repairs', form.value)
  ElMessage.success('登记成功')
  dialogVisible.value = false
  load()
}

async function assign(row) {
  const uid = users.value[0]?.id
  if (!uid) return
  await request.post(`/repairs/${row.id}/assign`, { assignee_id: uid })
  ElMessage.success('派单成功')
  load()
}

async function start(row) {
  await request.post(`/repairs/${row.id}/start`)
  ElMessage.success('已开始处理')
  load()
}

async function complete(row) {
  await request.post(`/repairs/${row.id}/complete`, { actual_cost: 0 })
  ElMessage.success('工单完成')
  load()
}

watch(() => form.value.community_id, async (v) => {
  if (v) houseList.value = await request.get(`/communities/${v}/houses`)
})

onMounted(async () => {
  communities.value = await request.get('/communities')
  users.value = await request.get('/users')
  load()
})
</script>
