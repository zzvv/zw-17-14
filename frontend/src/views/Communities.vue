<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-button type="primary" @click="dialogVisible = true" :icon="Plus">新增小区</el-button>
    </el-row>
    <el-table :data="communities" border v-loading="loading">
      <el-table-column prop="name" label="小区名称" />
      <el-table-column prop="address" label="地址" />
      <el-table-column prop="total_buildings" label="楼栋数" width="80" />
      <el-table-column prop="total_houses" label="房屋数" width="80" />
      <el-table-column prop="manager_name" label="负责人" width="100" />
      <el-table-column prop="manager_phone" label="电话" width="130" />
    </el-table>
    <el-dialog v-model="dialogVisible" title="新增小区" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="地址"><el-input v-model="form.address" /></el-form-item>
        <el-form-item label="负责人"><el-input v-model="form.manager_name" /></el-form-item>
        <el-form-item label="电话"><el-input v-model="form.manager_phone" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import request from '../api/request.js'

const loading = ref(false)
const communities = ref([])
const dialogVisible = ref(false)
const form = ref({ name: '', address: '', manager_name: '', manager_phone: '' })

async function load() {
  loading.value = true
  communities.value = await request.get('/communities')
  loading.value = false
}

async function submit() {
  await request.post('/communities', form.value)
  ElMessage.success('创建成功')
  dialogVisible.value = false
  load()
}

onMounted(load)
</script>
