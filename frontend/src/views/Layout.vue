<template>
  <el-container class="layout">
    <el-aside width="210px" class="aside">
      <div class="logo">
        <el-icon :size="22"><House /></el-icon>
        <span>智慧物业平台</span>
      </div>
      <el-menu :default-active="route.path" router class="menu" background-color="#1a2a3a" text-color="#b0b0c0" active-text-color="#409eff">
        <el-menu-item index="/dashboard"><el-icon><Odometer /></el-icon><span>数据看板</span></el-menu-item>
        <el-menu-item index="/communities"><el-icon><OfficeBuilding /></el-icon><span>小区管理</span></el-menu-item>
        <el-menu-item index="/houses"><el-icon><HomeFilled /></el-icon><span>房屋业主</span></el-menu-item>
        <el-menu-item index="/bills"><el-icon><Money /></el-icon><span>收费管理</span></el-menu-item>
        <el-menu-item index="/repairs"><el-icon><Tools /></el-icon><span>报修工单</span></el-menu-item>
        <el-menu-item index="/announcements"><el-icon><Bell /></el-icon><span>公告通知</span></el-menu-item>
        <el-menu-item index="/visitors"><el-icon><User /></el-icon><span>访客预约</span></el-menu-item>
        <el-menu-item index="/users" v-if="userStore.isAdmin"><el-icon><UserFilled /></el-icon><span>用户管理</span></el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <span class="header-title">{{ pageTitle }}</span>
        <div class="header-right">
          <el-tag v-if="userStore.userInfo" size="small" effect="plain">{{ userStore.userInfo.real_name || userStore.userInfo.username }}</el-tag>
          <el-button size="small" @click="logout" text><el-icon><SwitchButton /></el-icon> 退出</el-button>
        </div>
      </el-header>
      <el-main class="main"><router-view /></el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user.js'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const pageTitle = computed(() => {
  const map = {
    '/dashboard': '数据看板',
    '/communities': '小区管理',
    '/houses': '房屋业主',
    '/bills': '收费管理',
    '/repairs': '报修工单',
    '/announcements': '公告通知',
    '/visitors': '访客预约',
    '/users': '用户管理',
  }
  return map[route.path] || '物业平台'
})

function logout() {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout { height: 100vh; background: #f5f7fa; }
.aside { background: #1a2a3a; }
.logo { height: 56px; display: flex; align-items: center; gap: 10px; padding: 0 18px; color: #fff; font-size: 16px; font-weight: 600; border-bottom: 1px solid #2d4a5e; }
.menu { border-right: none; }
.header { display: flex; align-items: center; justify-content: space-between; background: #fff; border-bottom: 1px solid #e4e7ed; box-shadow: 0 1px 4px rgba(0,0,0,0.04); }
.header-title { font-size: 16px; font-weight: 600; color: #333; }
.header-right { display: flex; align-items: center; gap: 12px; }
.main { padding: 20px; overflow: auto; }
</style>
