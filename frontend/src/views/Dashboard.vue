<template>
  <div v-if="data">
    <el-row :gutter="16">
      <el-col :span="6" v-for="item in statCards" :key="item.label">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value" :style="{ color: item.color }">{{ item.value }}</div>
          <div class="stat-label">{{ item.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt-4">
      <el-col :span="8">
        <el-card>
          <template #header>月度收入趋势</template>
          <div ref="revenueChart" style="height: 280px"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>账单状态分布</template>
          <div ref="billChart" style="height: 280px"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>评分分布</template>
          <div ref="ratingChart" style="height: 280px"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt-4">
      <el-col :span="12">
        <el-card>
          <template #header>月度报修趋势</template>
          <div ref="repairChart" style="height: 280px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>报修工单状态分布</template>
          <div ref="repairStatusChart" style="height: 280px"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt-4">
      <el-col :span="12">
        <el-card>
          <template #header>最新公告</template>
          <el-table :data="data.announcements" size="small" :show-header="false">
            <el-table-column prop="title" label="标题" />
            <el-table-column prop="created_at" label="时间" width="140">
              <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>最新报修</template>
          <el-table :data="data.recent_repairs" size="small">
            <el-table-column prop="order_no" label="工单号" width="140" />
            <el-table-column prop="category" label="类型" width="80" />
            <el-table-column label="评价" width="100">
              <template #default="{ row }">
                <el-rate v-if="row.rating" :model-value="row.rating" disabled size="small" />
                <span v-else>-</span>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="80">
              <template #default="{ row }">
                <el-tag :type="repairStatusType(row.status)" size="small">{{ repairStatusLabel(row.status) }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import * as echarts from 'echarts'
import request from '../api/request.js'

const data = ref(null)
const revenueChart = ref()
const billChart = ref()
const ratingChart = ref()
const repairChart = ref()
const repairStatusChart = ref()
let rChart, bChart, rateChart, repChart, repStatusChart

const statCards = computed(() => {
  if (!data.value) return []
  const s = data.value.stats
  return [
    { label: '管理小区', value: s.total_communities, color: '#409eff' },
    { label: '房屋总数', value: s.total_houses, color: '#67c23a' },
    { label: '待缴账单', value: s.unpaid_bills, color: '#e6a23c' },
    { label: '待处理报修', value: s.pending_repairs, color: '#f56c6c' },
    { label: '已完成报修', value: s.total_completed_repairs, color: '#909399' },
    { label: '服务平均分', value: Number(s.avg_rating).toFixed(1) + ' 分', color: '#e6a23c' },
  ]
})

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleDateString()
}
function repairStatusType(s) {
  const map = { pending: 'danger', assigned: 'warning', processing: 'primary', completed: 'success', closed: 'info' }
  return map[s] || ''
}
function repairStatusLabel(s) {
  const map = { pending: '待处理', assigned: '已派单', processing: '处理中', completed: '已完成', closed: '已关闭' }
  return map[s] || s
}

function initCharts() {
  if (!data.value) return
  if (rChart) rChart.dispose()
  if (bChart) bChart.dispose()
  if (rateChart) rateChart.dispose()
  if (repChart) repChart.dispose()
  if (repStatusChart) repStatusChart.dispose()

  rChart = echarts.init(revenueChart.value)
  rChart.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: data.value.monthly_revenue.map(m => m.month) },
    yAxis: { type: 'value' },
    series: [{
      type: 'bar', data: data.value.monthly_revenue.map(m => m.revenue),
      itemStyle: { color: '#67c23a' }, barWidth: '50%'
    }]
  })

  bChart = echarts.init(billChart.value)
  bChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie', radius: ['40%', '70%'],
      data: data.value.bill_stats.map(b => ({
        name: b.status === 'unpaid' ? '待缴' : b.status === 'paid' ? '已缴' : '逾期',
        value: b.count
      })),
      label: { formatter: '{b}: {c} ({d}%)' }
    }]
  })

  rateChart = echarts.init(ratingChart.value)
  rateChart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    xAxis: { type: 'category', data: data.value.rating_stats.map(r => r.rating + '星') },
    yAxis: { type: 'value' },
    series: [{
      type: 'bar', data: data.value.rating_stats.map(r => r.count),
      itemStyle: {
        color: function(params) {
          const colors = ['#f56c6c', '#e6a23c', '#909399', '#67c23a', '#409eff']
          return colors[params.dataIndex]
        }
      },
      barWidth: '50%',
      label: { show: true, position: 'top' }
    }]
  })

  repChart = echarts.init(repairChart.value)
  repChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['报修总数', '已完成'], bottom: 0 },
    xAxis: { type: 'category', data: data.value.monthly_repairs.map(m => m.month) },
    yAxis: { type: 'value' },
    series: [
      { name: '报修总数', type: 'line', data: data.value.monthly_repairs.map(m => m.total), smooth: true, itemStyle: { color: '#409eff' } },
      { name: '已完成', type: 'line', data: data.value.monthly_repairs.map(m => m.completed), smooth: true, itemStyle: { color: '#67c23a' } }
    ]
  })

  repStatusChart = echarts.init(repairStatusChart.value)
  repStatusChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie', radius: ['40%', '70%'],
      data: data.value.repair_status_stats.map(s => ({
        name: repairStatusLabel(s.status),
        value: s.count
      })),
      label: { formatter: '{b}: {c} ({d}%)' }
    }]
  })
}

async function load() {
  data.value = await request.get('/dashboard')
  setTimeout(initCharts, 100)
}

onMounted(() => {
  load()
  window.addEventListener('resize', () => {
    rChart?.resize(); bChart?.resize()
    rateChart?.resize(); repChart?.resize(); repStatusChart?.resize()
  })
})
onUnmounted(() => {
  rChart?.dispose(); bChart?.dispose()
  rateChart?.dispose(); repChart?.dispose(); repStatusChart?.dispose()
})
</script>

<style scoped>
.stat-card { text-align: center; }
.stat-value { font-size: 32px; font-weight: bold; margin-bottom: 4px; }
.stat-label { font-size: 13px; color: #999; }
.mt-4 { margin-top: 16px; }
</style>
