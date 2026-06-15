<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-button type="primary" @click="dialogVisible = true" :icon="Plus">发布公告</el-button>
    </el-row>
    <el-table :data="announcements" border v-loading="loading">
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="community.name" label="小区" />
      <el-table-column prop="is_top" label="置顶" width="80">
        <template #default="{ row }"><el-tag v-if="row.is_top" type="danger">置顶</el-tag></template>
      </el-table-column>
      <el-table-column prop="created_at" label="发布时间" width="140">
        <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="100">
        <template #default="{ row }"><el-button type="danger" size="small" text @click="del(row)">删除</el-button></template>
      </el-table-column>
    </el-table>
    <el-dialog v-model="dialogVisible" title="发布公告" width="600px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="小区"><el-select v-model="form.community_id" style="width: 100%"><el-option v-for="c in communities" :key="c.id" :label="c.name" :value="c.id" /></el-select></el-form-item>
        <el-form-item label="标题"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="内容"><el-input v-model="form.content" type="textarea" rows="5" /></el-form-item>
        <el-form-item label="置顶"><el-switch v-model="form.is_top" /></el-form-item>
      </el-form>
      <template #footer><el-button @click="dialogVisible = false">取消</el-button><el-button type="primary" @click="submit">发布</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import request from '../api/request.js'

const loading = ref(false)
const announcements = ref([])
const communities = ref([])
const dialogVisible = ref(false)
const form = ref({ community_id: '', title: '', content: '', is_top: false })

function formatDate(d) { if (!d) return '-'; return new Date(d).toLocaleDateString() }

async function load() {
  loading.value = true
  announcements.value = await request.get('/announcements')
  loading.value = false
}

async function submit() {
  await request.post('/announcements', form.value)
  ElMessage.success('发布成功')
  dialogVisible.value = false
  load()
}

async function del(row) {
  await request.delete(`/announcements/${row.id}`)
  ElMessage.success('删除成功')
  load()
}

onMounted(async () => {
  communities.value = await request.get('/communities')
  load()
})
</script>
