<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-select v-model="filter.status" placeholder="状态" clearable style="width: 140px" @change="load">
        <el-option label="待缴" value="unpaid" /><el-option label="已缴" value="paid" /><el-option label="逾期" value="overdue" />
      </el-select>
      <el-button type="primary" @click="dialogVisible = true" :icon="Plus">生成账单</el-button>
    </el-row>
    <el-table :data="bills" border v-loading="loading">
      <el-table-column prop="bill_no" label="账单号" width="160" />
      <el-table-column prop="house.owner_name" label="业主" />
      <el-table-column prop="fee_item.name" label="收费项目" />
      <el-table-column prop="amount" label="金额" width="100" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }"><el-tag :type="row.status === 'paid' ? 'success' : row.status === 'overdue' ? 'danger' : 'warning'">{{ statusLabel(row.status) }}</el-tag></template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }"><el-button v-if="row.status !== 'paid'" type="primary" size="small" @click="pay(row)">缴费</el-button></template>
      </el-table-column>
    </el-table>
    <el-dialog v-model="dialogVisible" title="生成账单" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="小区"><el-select v-model="form.community_id" style="width: 100%"><el-option v-for="c in communities" :key="c.id" :label="c.name" :value="c.id" /></el-select></el-form-item>
        <el-form-item label="房屋"><el-select v-model="form.house_id" style="width: 100%"><el-option v-for="h in houseList" :key="h.id" :label="h.room_no + ' - ' + h.owner_name" :value="h.id" /></el-select></el-form-item>
        <el-form-item label="收费项"><el-select v-model="form.fee_item_id" style="width: 100%"><el-option v-for="f in feeItems" :key="f.id" :label="f.name" :value="f.id" /></el-select></el-form-item>
        <el-form-item label="金额"><el-input-number v-model="form.amount" :min="0" style="width: 100%" /></el-form-item>
        <el-form-item label="截止日期"><el-date-picker v-model="form.due_date" type="date" style="width: 100%" /></el-form-item>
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
const bills = ref([])
const communities = ref([])
const houseList = ref([])
const feeItems = ref([])
const filter = ref({ status: '' })
const dialogVisible = ref(false)
const form = ref({ community_id: '', house_id: '', fee_item_id: '', amount: 0, due_date: '', period_start: new Date(), period_end: new Date() })

function statusLabel(s) { return { unpaid: '待缴', paid: '已缴', overdue: '逾期' }[s] || s }

async function load() {
  loading.value = true
  const params = {}
  if (filter.value.status) params.status = filter.value.status
  bills.value = await request.get('/fees/bills', { params })
  loading.value = false
}

async function submit() {
  await request.post('/fees/bills', form.value)
  ElMessage.success('生成成功')
  dialogVisible.value = false
  load()
}

async function pay(row) {
  await request.post(`/fees/bills/${row.id}/pay`, { bill_id: row.id, amount: row.amount + row.late_fee - row.paid_amount, payment_method: 'cash' })
  ElMessage.success('缴费成功')
  load()
}

watch(() => form.value.community_id, async (v) => {
  if (v) houseList.value = await request.get(`/communities/${v}/houses`)
})

onMounted(async () => {
  communities.value = await request.get('/communities')
  feeItems.value = await request.get('/fees/items')
  load()
})
</script>
