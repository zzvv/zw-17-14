<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-select v-model="filter.status" placeholder="状态" clearable style="width: 140px" @change="load">
        <el-option label="待审批" value="pending" />
        <el-option label="已批准" value="approved" />
        <el-option label="已签到" value="checked_in" />
      </el-select>
      <el-button type="primary" @click="dialogVisible = true" :icon="Plus">访客预约</el-button>
    </el-row>
    <el-table :data="visitors" border v-loading="loading">
      <el-table-column prop="visitor_name" label="访客姓名" />
      <el-table-column prop="visitor_phone" label="电话" />
      <el-table-column prop="house.owner_name" label="拜访业主" />
      <el-table-column prop="visit_date" label="到访时间">
        <template #default="{ row }">{{ formatDate(row.visit_date) }}</template>
      </el-table-column>
      <el-table-column prop="visit_purpose" label="事由" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }"><el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag></template>
      </el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" type="primary" size="small" @click="approve(row)">批准</el-button>
          <el-button v-if="row.status === 'approved'" type="success" size="small" @click="checkin(row)">签到</el-button>
          <el-button v-if="row.status === 'checked_in'" size="small" @click="checkout(row)">签离</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-dialog v-model="dialogVisible" title="访客预约" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="小区"><el-select v-model="form.community_id" style="width: 100%"><el-option v-for="c in communities" :key="c.id" :label="c.name" :value="c.id" /></el-select></el-form-item>
        <el-form-item label="房屋"><el-select v-model="form.house_id" style="width: 100%"><el-option v-for="h in houseList" :key="h.id" :label="h.room_no + ' - ' + h.owner_name" :value="h.id" /></el-select></el-form-item>
        <el-form-item label="姓名"><el-input v-model="form.visitor_name" /></el-form-item>
        <el-form-item label="电话"><el-input v-model="form.visitor_phone" /></el-form-item>
        <el-form-item label="到访时间"><el-date-picker v-model="form.visit_date" type="datetime" style="width: 100%" /></el-form-item>
        <el-form-item label="事由"><el-input v-model="form.visit_purpose" /></el-form-item>
      </el-form>
      <template #footer><el-button @click="dialogVisible = false">取消</el-button><el-button type="primary" @click="submit">确定</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import request from '../api/request.js'

const loading = ref(false)
const visitors = ref([])
const communities = ref([])
const houseList = ref([])
const filter = ref({ status: '' })
const dialogVisible = ref(false)
const form = ref({ community_id: '', house_id: '', visitor_name: '', visitor_phone: '', visit_date: '', visit_purpose: '' })

function statusLabel(s) { return { pending: '待审批', approved: '已批准', rejected: '已拒绝', checked_in: '已签到', checked_out: '已签离' }[s] || s }
function statusType(s) { return { pending: 'warning', approved: 'success', rejected: 'danger', checked_in: 'primary', checked_out: 'info' }[s] || '' }
function formatDate(d) { if (!d) return '-'; return new Date(d).toLocaleString() }

async function load() {
  loading.value = true
  const params = {}
  if (filter.value.status) params.status = filter.value.status
  visitors.value = await request.get('/visitors', { params })
  loading.value = false
}

async function submit() {
  await request.post('/visitors', form.value)
  ElMessage.success('预约成功')
  dialogVisible.value = false
  load()
}

async function approve(row) { await request.post(`/visitors/${row.id}/approve`); ElMessage.success('已批准'); load() }
async function checkin(row) { await request.post(`/visitors/${row.id}/checkin`); ElMessage.success('已签到'); load() }
async function checkout(row) { await request.post(`/visitors/${row.id}/checkout`); ElMessage.success('已签离'); load() }

watch(() => form.value.community_id, async (v) => { if (v) houseList.value = await request.get(`/communities/${v}/houses`) })

onMounted(async () => {
  communities.value = await request.get('/communities')
  load()
})
</script>
