<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-select v-model="filter.status" placeholder="状态" clearable style="width: 140px" @change="load">
        <el-option label="待处理" value="pending" />
        <el-option label="已派单" value="assigned" />
        <el-option label="处理中" value="processing" />
        <el-option label="已完成" value="completed" />
        <el-option label="已关闭" value="closed" />
      </el-select>
      <el-button type="primary" @click="openCreateDialog" :icon="Plus">报修登记</el-button>
    </el-row>

    <el-table :data="repairs" border v-loading="loading">
      <el-table-column prop="order_no" label="工单号" width="150" />
      <el-table-column prop="house.owner_name" label="业主" width="100" />
      <el-table-column prop="category" label="类型" width="100" />
      <el-table-column prop="description" label="描述" show-overflow-tooltip />
      <el-table-column label="费用" width="120">
        <template #default="{ row }">
          <div>预估: ¥{{ row.estimated_cost || 0 }}</div>
          <div style="color: #67c23a">实际: ¥{{ row.actual_cost || 0 }}</div>
        </template>
      </el-table-column>
      <el-table-column label="评价" width="100">
        <template #default="{ row }">
          <el-rate v-if="row.rating" :model-value="row.rating" disabled size="small" />
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="280">
        <template #default="{ row }">
          <el-button type="primary" size="small" @click="viewDetail(row)">详情</el-button>
          <el-button v-if="row.status === 'pending'" type="primary" size="small" @click="assign(row)">派单</el-button>
          <el-button v-if="row.status === 'assigned'" type="warning" size="small" @click="start(row)">开始</el-button>
          <el-button v-if="row.status === 'processing'" type="success" size="small" @click="openCompleteDialog(row)">完成</el-button>
          <el-button v-if="row.status === 'completed'" type="warning" size="small" @click="openRateDialog(row)">评价</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="createDialogVisible" title="报修登记" width="500px">
      <el-form :model="createForm" label-width="80px">
        <el-form-item label="小区">
          <el-select v-model="createForm.community_id" style="width: 100%">
            <el-option v-for="c in communities" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="房屋">
          <el-select v-model="createForm.house_id" style="width: 100%">
            <el-option v-for="h in houseList" :key="h.id" :label="h.room_no + ' - ' + h.owner_name" :value="h.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型"><el-input v-model="createForm.category" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="createForm.description" type="textarea" /></el-form-item>
        <el-form-item label="联系人"><el-input v-model="createForm.reporter_name" /></el-form-item>
        <el-form-item label="电话"><el-input v-model="createForm.reporter_phone" /></el-form-item>
        <el-form-item label="现场图片">
          <el-upload
            action="#"
            list-type="picture-card"
            :auto-upload="false"
            :on-change="handleCreatePhotoChange"
            :file-list="createPhotoList"
            multiple
          >
            <el-icon><Plus /></el-icon>
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCreate">提交</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="detailDialogVisible" title="工单详情" width="900px">
      <el-descriptions v-if="currentOrder" :column="3" border>
        <el-descriptions-item label="工单号">{{ currentOrder.order_no }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="statusType(currentOrder.status)" size="small">{{ statusLabel(currentOrder.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="类型">{{ currentOrder.category }}</el-descriptions-item>
        <el-descriptions-item label="业主">{{ currentOrder.house?.owner_name }}</el-descriptions-item>
        <el-descriptions-item label="房屋">{{ currentOrder.house?.room_no }}</el-descriptions-item>
        <el-descriptions-item label="联系人">{{ currentOrder.reporter_name }} ({{ currentOrder.reporter_phone }})</el-descriptions-item>
        <el-descriptions-item label="处理人">{{ currentOrder.assignee?.real_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="预估费用">¥{{ currentOrder.estimated_cost || 0 }}</el-descriptions-item>
        <el-descriptions-item label="实际费用">¥{{ currentOrder.actual_cost || 0 }}</el-descriptions-item>
        <el-descriptions-item label="问题描述" :span="3">{{ currentOrder.description }}</el-descriptions-item>
        <el-descriptions-item label="业主评价" :span="3" v-if="currentOrder.rating">
          <el-rate :model-value="currentOrder.rating" disabled />
          <span style="margin-left: 12px">{{ currentOrder.feedback }}</span>
        </el-descriptions-item>
      </el-descriptions>

      <el-tabs v-model="activeTab" class="mt-4">
        <el-tab-pane label="现场图片" name="photos">
          <el-upload
            v-if="currentOrder && currentOrder.status !== 'closed'"
            action="#"
            list-type="picture-card"
            :auto-upload="false"
            :on-change="handlePhotoChange"
            :file-list="photoList"
            multiple
          >
            <el-icon><Plus /></el-icon>
          </el-upload>
          <el-button v-if="photoList.length > 0 && photoToUpload.length > 0" type="primary" class="mb-2" @click="uploadPhotos">上传图片</el-button>
          <div v-if="currentOrderPhotos.length > 0" class="photo-gallery">
            <el-image
              v-for="(p, idx) in currentOrderPhotos"
              :key="idx"
              :src="p.photo_url"
              :preview-src-list="currentOrderPhotos.map(x => x.photo_url)"
              fit="cover"
              style="width: 120px; height: 120px; margin: 8px; border-radius: 4px;"
            />
          </div>
          <el-empty v-else description="暂无图片" />
        </el-tab-pane>

        <el-tab-pane label="耗材明细" name="materials">
          <el-button v-if="currentOrder && currentOrder.status === 'processing'" type="primary" size="small" class="mb-2" @click="openAddMaterialDialog">添加耗材</el-button>
          <el-table :data="currentOrderMaterials" border size="small">
            <el-table-column prop="material_name" label="耗材名称" />
            <el-table-column prop="quantity" label="数量" width="80" />
            <el-table-column prop="unit_price" label="单价(元)" width="100">
              <template #default="{ row }">¥{{ row.unit_price }}</template>
            </el-table-column>
            <el-table-column prop="total_price" label="小计(元)" width="100">
              <template #default="{ row }">¥{{ row.total_price }}</template>
            </el-table-column>
            <el-table-column prop="remark" label="备注" />
            <el-table-column label="操作" width="80" v-if="currentOrder && currentOrder.status === 'processing'">
              <template #default="{ row }">
                <el-button type="danger" size="small" @click="deleteMaterial(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div class="mt-2" style="text-align: right; font-weight: bold;">
            耗材合计: ¥{{ materialTotal }}
          </div>
        </el-tab-pane>

        <el-tab-pane label="人工费用" name="labors">
          <el-button v-if="currentOrder && currentOrder.status === 'processing'" type="primary" size="small" class="mb-2" @click="openAddLaborDialog">添加工人</el-button>
          <el-table :data="currentOrderLabors" border size="small">
            <el-table-column prop="worker_name" label="工人姓名" />
            <el-table-column prop="work_type" label="工种" />
            <el-table-column prop="work_hours" label="工时(小时)" width="100" />
            <el-table-column prop="hourly_rate" label="时薪(元)" width="100">
              <template #default="{ row }">¥{{ row.hourly_rate }}</template>
            </el-table-column>
            <el-table-column prop="total_price" label="小计(元)" width="100">
              <template #default="{ row }">¥{{ row.total_price }}</template>
            </el-table-column>
            <el-table-column prop="remark" label="备注" />
            <el-table-column label="操作" width="80" v-if="currentOrder && currentOrder.status === 'processing'">
              <template #default="{ row }">
                <el-button type="danger" size="small" @click="deleteLabor(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div class="mt-2" style="text-align: right; font-weight: bold;">
            人工合计: ¥{{ laborTotal }}
          </div>
        </el-tab-pane>

        <el-tab-pane label="状态变更记录" name="history">
          <el-timeline>
            <el-timeline-item
              v-for="(h, idx) in currentOrderHistory"
              :key="idx"
              :timestamp="formatDateTime(h.created_at)"
              :type="timelineType(h.new_status)"
              :icon="timelineIcon(h.new_status)"
            >
              <h4>{{ statusLabel(h.new_status) }}</h4>
              <p style="color: #909399; font-size: 13px;">
                操作人: {{ h.operator?.real_name || '系统' }}
                <span v-if="h.remark"> | {{ h.remark }}</span>
              </p>
              <p v-if="h.old_status" style="color: #c0c4cc; font-size: 12px;">
                由 {{ statusLabel(h.old_status) }} 变更
              </p>
            </el-timeline-item>
          </el-timeline>
        </el-tab-pane>
      </el-tabs>

      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="completeDialogVisible" title="完成工单" width="600px">
      <el-form :model="completeForm" label-width="100px">
        <el-form-item label="现场图片">
          <el-upload
            action="#"
            list-type="picture-card"
            :auto-upload="false"
            :on-change="handleCompletePhotoChange"
            :file-list="completePhotoList"
            multiple
          >
            <el-icon><Plus /></el-icon>
          </el-upload>
        </el-form-item>
        <el-divider content-position="left">耗材明细</el-divider>
        <el-table :data="completeForm.materials" border size="small">
          <el-table-column label="耗材名称">
            <template #default="{ row }">
              <el-input v-model="row.material_name" size="small" />
            </template>
          </el-table-column>
          <el-table-column label="数量" width="90">
            <template #default="{ row }">
              <el-input-number v-model="row.quantity" :min="1" size="small" />
            </template>
          </el-table-column>
          <el-table-column label="单价" width="110">
            <template #default="{ row }">
              <el-input-number v-model="row.unit_price" :min="0" :precision="2" size="small" />
            </template>
          </el-table-column>
          <el-table-column label="小计" width="100">
            <template #default="{ row }">¥{{ (row.quantity * row.unit_price).toFixed(2) }}</template>
          </el-table-column>
          <el-table-column label="操作" width="70">
            <template #default="{ $index }">
              <el-button type="danger" link @click="completeForm.materials.splice($index, 1)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
        <el-button type="primary" size="small" plain class="mt-2" @click="addCompleteMaterial">+ 添加耗材</el-button>

        <el-divider content-position="left">人工费用</el-divider>
        <el-table :data="completeForm.labors" border size="small">
          <el-table-column label="工人姓名">
            <template #default="{ row }">
              <el-input v-model="row.worker_name" size="small" />
            </template>
          </el-table-column>
          <el-table-column label="工种">
            <template #default="{ row }">
              <el-input v-model="row.work_type" size="small" />
            </template>
          </el-table-column>
          <el-table-column label="工时" width="90">
            <template #default="{ row }">
              <el-input-number v-model="row.work_hours" :min="0" :precision="2" size="small" />
            </template>
          </el-table-column>
          <el-table-column label="时薪" width="110">
            <template #default="{ row }">
              <el-input-number v-model="row.hourly_rate" :min="0" :precision="2" size="small" />
            </template>
          </el-table-column>
          <el-table-column label="小计" width="100">
            <template #default="{ row }">¥{{ (row.work_hours * row.hourly_rate).toFixed(2) }}</template>
          </el-table-column>
          <el-table-column label="操作" width="70">
            <template #default="{ $index }">
              <el-button type="danger" link @click="completeForm.labors.splice($index, 1)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
        <el-button type="primary" size="small" plain class="mt-2" @click="addCompleteLabor">+ 添加工人</el-button>

        <el-divider />
        <el-form-item label="实际费用">
          <el-input-number v-model="completeForm.actual_cost" :min="0" :precision="2" />
          <span class="ml-2" style="color: #909399;">自动计算: ¥{{ completeCalculatedCost.toFixed(2) }}</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="completeDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitComplete">确认完成</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="materialDialogVisible" title="添加耗材" width="400px">
      <el-form :model="materialForm" label-width="80px">
        <el-form-item label="耗材名称"><el-input v-model="materialForm.material_name" /></el-form-item>
        <el-form-item label="数量"><el-input-number v-model="materialForm.quantity" :min="1" /></el-form-item>
        <el-form-item label="单价"><el-input-number v-model="materialForm.unit_price" :min="0" :precision="2" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="materialForm.remark" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="materialDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitMaterial">添加</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="laborDialogVisible" title="添加工人" width="400px">
      <el-form :model="laborForm" label-width="80px">
        <el-form-item label="工人姓名"><el-input v-model="laborForm.worker_name" /></el-form-item>
        <el-form-item label="工种"><el-input v-model="laborForm.work_type" /></el-form-item>
        <el-form-item label="工时"><el-input-number v-model="laborForm.work_hours" :min="0" :precision="2" /></el-form-item>
        <el-form-item label="时薪"><el-input-number v-model="laborForm.hourly_rate" :min="0" :precision="2" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="laborForm.remark" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="laborDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitLabor">添加</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="rateDialogVisible" title="业主评价" width="450px">
      <el-form :model="rateForm" label-width="80px">
        <el-form-item label="评分">
          <el-rate v-model="rateForm.rating" :max="5" />
        </el-form-item>
        <el-form-item label="评价">
          <el-input v-model="rateForm.feedback" type="textarea" :rows="4" placeholder="请输入您的评价..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitRate">提交评价</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { Plus, CircleCheck, Clock, Edit, View, ChatDotRound } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../api/request.js'

const loading = ref(false)
const repairs = ref([])
const communities = ref([])
const houseList = ref([])
const users = ref([])
const filter = ref({ status: '' })
const activeTab = ref('photos')

const createDialogVisible = ref(false)
const createForm = ref({ community_id: '', house_id: '', category: '', description: '', reporter_name: '', reporter_phone: '' })
const createPhotoList = ref([])
const createPhotoFiles = ref([])

const detailDialogVisible = ref(false)
const currentOrder = ref(null)
const currentOrderPhotos = ref([])
const currentOrderHistory = ref([])
const currentOrderMaterials = ref([])
const currentOrderLabors = ref([])
const photoList = ref([])
const photoToUpload = ref([])

const completeDialogVisible = ref(false)
const completeForm = ref({ actual_cost: 0, materials: [], labors: [], photos: [] })
const completePhotoList = ref([])
const completePhotoFiles = ref([])

const materialDialogVisible = ref(false)
const materialForm = ref({ material_name: '', quantity: 1, unit_price: 0, remark: '' })

const laborDialogVisible = ref(false)
const laborForm = ref({ worker_name: '', work_type: '', work_hours: 0, hourly_rate: 0, remark: '' })

const rateDialogVisible = ref(false)
const rateForm = ref({ rating: 5, feedback: '' })

const materialTotal = computed(() => {
  return currentOrderMaterials.value.reduce((sum, m) => sum + parseFloat(m.total_price || 0), 0).toFixed(2)
})
const laborTotal = computed(() => {
  return currentOrderLabors.value.reduce((sum, l) => sum + parseFloat(l.total_price || 0), 0).toFixed(2)
})
const completeCalculatedCost = computed(() => {
  const matCost = completeForm.value.materials.reduce((sum, m) => sum + (m.quantity * m.unit_price), 0)
  const labCost = completeForm.value.labors.reduce((sum, l) => sum + (l.work_hours * l.hourly_rate), 0)
  return matCost + labCost
})

function statusLabel(s) {
  return { pending: '待处理', assigned: '已派单', processing: '处理中', completed: '已完成', closed: '已关闭' }[s] || s
}
function statusType(s) {
  return { pending: 'danger', assigned: 'warning', processing: 'primary', completed: 'success', closed: 'info' }[s] || ''
}
function timelineType(s) {
  return { pending: 'danger', assigned: 'warning', processing: 'primary', completed: 'success', closed: 'info' }[s] || ''
}
function timelineIcon(s) {
  return { pending: Clock, assigned: Edit, processing: View, completed: CircleCheck, closed: ChatDotRound }[s] || null
}
function formatDateTime(d) {
  if (!d) return ''
  return new Date(d).toLocaleString('zh-CN')
}

async function load() {
  loading.value = true
  const params = {}
  if (filter.value.status) params.status = filter.value.status
  repairs.value = await request.get('/repairs', { params })
  loading.value = false
}

function openCreateDialog() {
  createForm.value = { community_id: '', house_id: '', category: '', description: '', reporter_name: '', reporter_phone: '' }
  createPhotoList.value = []
  createPhotoFiles.value = []
  createDialogVisible.value = true
}

function handleCreatePhotoChange(uploadFile, uploadFiles) {
  createPhotoFiles.value = uploadFiles.map(f => f.raw)
  createPhotoList.value = uploadFiles
}

async function submitCreate() {
  if (!createForm.value.community_id || !createForm.value.house_id || !createForm.value.description) {
    ElMessage.warning('请填写必填项')
    return
  }
  const order = await request.post('/repairs', createForm.value)
  if (createPhotoFiles.value.length > 0) {
    const formData = new FormData()
    createPhotoFiles.value.forEach(f => formData.append('files', f))
    await request.post(`/repairs/${order.id}/photos`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
  ElMessage.success('登记成功')
  createDialogVisible.value = false
  load()
}

async function viewDetail(row) {
  currentOrder.value = await request.get(`/repairs/${row.id}`)
  currentOrderPhotos.value = await request.get(`/repairs/${row.id}/photos`)
  currentOrderHistory.value = await request.get(`/repairs/${row.id}/history`)
  currentOrderMaterials.value = await request.get(`/repairs/${row.id}/materials`)
  currentOrderLabors.value = await request.get(`/repairs/${row.id}/labors`)
  photoList.value = []
  photoToUpload.value = []
  detailDialogVisible.value = true
}

function handlePhotoChange(uploadFile, uploadFiles) {
  photoToUpload.value = uploadFiles.map(f => f.raw)
  photoList.value = uploadFiles
}

async function uploadPhotos() {
  if (!currentOrder.value || photoToUpload.value.length === 0) return
  const formData = new FormData()
  photoToUpload.value.forEach(f => formData.append('files', f))
  await request.post(`/repairs/${currentOrder.value.id}/photos`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  ElMessage.success('上传成功')
  photoList.value = []
  photoToUpload.value = []
  currentOrderPhotos.value = await request.get(`/repairs/${currentOrder.value.id}/photos`)
}

function openCompleteDialog(row) {
  currentOrder.value = row
  completeForm.value = { actual_cost: 0, materials: [], labors: [], photos: [] }
  completePhotoList.value = []
  completePhotoFiles.value = []
  completeDialogVisible.value = true
}

function handleCompletePhotoChange(uploadFile, uploadFiles) {
  completePhotoFiles.value = uploadFiles.map(f => f.raw)
  completePhotoList.value = uploadFiles
}

function addCompleteMaterial() {
  completeForm.value.materials.push({ material_name: '', quantity: 1, unit_price: 0 })
}
function addCompleteLabor() {
  completeForm.value.labors.push({ worker_name: '', work_type: '', work_hours: 0, hourly_rate: 0 })
}

async function submitComplete() {
  if (!currentOrder.value) return
  let actualCost = completeForm.value.actual_cost
  if (!actualCost || actualCost <= 0) {
    actualCost = completeCalculatedCost.value
  }
  await request.post(`/repairs/${currentOrder.value.id}/complete`, {
    actual_cost: actualCost,
    materials: completeForm.value.materials.filter(m => m.material_name),
    labors: completeForm.value.labors.filter(l => l.worker_name),
    photos: []
  })
  if (completePhotoFiles.value.length > 0) {
    const formData = new FormData()
    completePhotoFiles.value.forEach(f => formData.append('files', f))
    await request.post(`/repairs/${currentOrder.value.id}/photos`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
  ElMessage.success('工单完成')
  completeDialogVisible.value = false
  load()
}

async function assign(row) {
  const uid = users.value[0]?.id
  if (!uid) {
    ElMessage.warning('没有可用的处理人员')
    return
  }
  await request.post(`/repairs/${row.id}/assign`, { assignee_id: uid })
  ElMessage.success('派单成功')
  load()
}

async function start(row) {
  await request.post(`/repairs/${row.id}/start`)
  ElMessage.success('已开始处理')
  load()
}

function openAddMaterialDialog() {
  materialForm.value = { material_name: '', quantity: 1, unit_price: 0, remark: '' }
  materialDialogVisible.value = true
}

async function submitMaterial() {
  if (!currentOrder.value || !materialForm.value.material_name) {
    ElMessage.warning('请填写耗材名称')
    return
  }
  await request.post(`/repairs/${currentOrder.value.id}/materials`, materialForm.value)
  ElMessage.success('添加成功')
  materialDialogVisible.value = false
  currentOrderMaterials.value = await request.get(`/repairs/${currentOrder.value.id}/materials`)
}

async function deleteMaterial(row) {
  await ElMessageBox.confirm('确定删除该耗材记录吗？', '提示', { type: 'warning' })
  await request.delete(`/repairs/materials/${row.id}`)
  ElMessage.success('删除成功')
  currentOrderMaterials.value = await request.get(`/repairs/${currentOrder.value.id}/materials`)
}

function openAddLaborDialog() {
  laborForm.value = { worker_name: '', work_type: '', work_hours: 0, hourly_rate: 0, remark: '' }
  laborDialogVisible.value = true
}

async function submitLabor() {
  if (!currentOrder.value || !laborForm.value.worker_name) {
    ElMessage.warning('请填写工人姓名')
    return
  }
  await request.post(`/repairs/${currentOrder.value.id}/labors`, laborForm.value)
  ElMessage.success('添加成功')
  laborDialogVisible.value = false
  currentOrderLabors.value = await request.get(`/repairs/${currentOrder.value.id}/labors`)
}

async function deleteLabor(row) {
  await ElMessageBox.confirm('确定删除该人工记录吗？', '提示', { type: 'warning' })
  await request.delete(`/repairs/labors/${row.id}`)
  ElMessage.success('删除成功')
  currentOrderLabors.value = await request.get(`/repairs/${currentOrder.value.id}/labors`)
}

function openRateDialog(row) {
  currentOrder.value = row
  rateForm.value = { rating: 5, feedback: '' }
  rateDialogVisible.value = true
}

async function submitRate() {
  if (!currentOrder.value) return
  await request.post(`/repairs/${currentOrder.value.id}/rate`, rateForm.value)
  ElMessage.success('评价成功')
  rateDialogVisible.value = false
  load()
}

watch(() => createForm.value.community_id, async (v) => {
  if (v) houseList.value = await request.get(`/communities/${v}/houses`)
})

onMounted(async () => {
  communities.value = await request.get('/communities')
  users.value = await request.get('/users')
  load()
})
</script>

<style scoped>
.photo-gallery {
  display: flex;
  flex-wrap: wrap;
}
.ml-2 { margin-left: 8px; }
.mt-2 { margin-top: 8px; }
.mb-2 { margin-bottom: 8px; }
.mb-4 { margin-bottom: 16px; }
</style>
