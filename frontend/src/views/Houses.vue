<template>
  <div>
    <el-row :gutter="12" class="mb-4">
      <el-col :span="6"><el-input v-model="filter.keyword" placeholder="搜索业主/房号" clearable @keyup.enter="load" /></el-col>
      <el-col :span="6"><el-select v-model="filter.community_id" placeholder="选择小区" clearable style="width: 100%" @change="load"><el-option v-for="c in communities" :key="c.id" :label="c.name" :value="c.id" /></el-select></el-col>
      <el-col :span="6"><el-button type="primary" @click="load" :icon="Search">查询</el-button></el-col>
    </el-row>
    <el-table :data="houses" border v-loading="loading">
      <el-table-column prop="community.name" label="小区" />
      <el-table-column prop="building.name" label="楼栋" width="100" />
      <el-table-column prop="unit_no" label="单元" width="80" />
      <el-table-column prop="floor" label="楼层" width="70" />
      <el-table-column prop="room_no" label="房号" width="80" />
      <el-table-column prop="area_sqm" label="面积" width="80" />
      <el-table-column prop="owner_name" label="业主" />
      <el-table-column prop="owner_phone" label="电话" />
      <el-table-column prop="is_occupied" label="状态" width="80">
        <template #default="{ row }"><el-tag :type="row.is_occupied ? 'success' : 'info'">{{ row.is_occupied ? '已入住' : '空置' }}</el-tag></template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Search } from '@element-plus/icons-vue'
import request from '../api/request.js'

const loading = ref(false)
const houses = ref([])
const communities = ref([])
const filter = ref({ keyword: '', community_id: '' })

async function load() {
  loading.value = true
  const params = {}
  if (filter.value.keyword) params.keyword = filter.value.keyword
  if (filter.value.community_id) params.community_id = filter.value.community_id
  houses.value = await request.get('/houses', { params })
  loading.value = false
}

onMounted(async () => {
  communities.value = await request.get('/communities')
  load()
})
</script>
