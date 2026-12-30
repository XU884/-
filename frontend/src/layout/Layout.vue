<template>
  <el-container class="layout">
    <!-- 桌面端侧边栏 -->
    <el-aside v-if="!isMobile" :width="collapsed ? '64px' : '220px'" class="aside">
      <div class="logo" @click="$router.push('/home')">
        <el-icon :size="26" color="#409eff"><School /></el-icon>
        <span v-if="!collapsed" class="logo-text">大学成绩管理系统</span>
      </div>
      <el-menu :default-active="$route.path" :collapse="collapsed" router class="menu">
        <el-menu-item v-for="item in menus" :key="item.path" :index="item.path">
          <el-icon><component :is="item.icon" /></el-icon>
          <template #title>{{ item.title }}</template>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <!-- 移动端抽屉菜单 -->
    <el-drawer v-else v-model="drawer" direction="ltr" size="220px" :with-header="false">
      <div class="logo" @click="drawer = false; $router.push('/home')">
        <el-icon :size="26" color="#409eff"><School /></el-icon>
        <span class="logo-text">大学成绩管理系统</span>
      </div>
      <el-menu :default-active="$route.path" router class="menu" @select="drawer = false">
        <el-menu-item v-for="item in menus" :key="item.path" :index="item.path">
          <el-icon><component :is="item.icon" /></el-icon>
          <template #title>{{ item.title }}</template>
        </el-menu-item>
      </el-menu>
    </el-drawer>

    <el-container>
      <el-header class="header">
        <div class="header-left">
          <el-icon v-if="isMobile" class="menu-toggle" @click="drawer = true"><Menu /></el-icon>
          <el-icon v-else class="menu-toggle" @click="collapsed = !collapsed">
            <Expand v-if="collapsed" /><Fold v-else />
          </el-icon>
          <span class="page-title">{{ $route.meta.title || '' }}</span>
        </div>
        <div class="header-right">
          <el-tag size="small" :type="roleTagType" class="hide-on-mobile">{{ roleText }}</el-tag>
          <el-dropdown @command="onCommand">
            <span class="user-info">
              <el-avatar :size="30" class="avatar">{{ (store.realName || 'U').slice(0, 1) }}</el-avatar>
              <span class="hide-on-mobile">{{ store.realName }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>个人中心
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { useUserStore } from '../store/user'

const store = useUserStore()
const router = useRouter()
const collapsed = ref(false)
const drawer = ref(false)
const isMobile = ref(window.innerWidth < 768)

const onResize = () => { isMobile.value = window.innerWidth < 768 }
onMounted(() => window.addEventListener('resize', onResize))
onBeforeUnmount(() => window.removeEventListener('resize', onResize))

const menuConfig = {
  ADMIN: [
    { path: '/admin/dashboard', title: '仪表盘', icon: 'Odometer' },
    { path: '/admin/users', title: '用户管理', icon: 'User' },
    { path: '/admin/org', title: '学院专业班级', icon: 'School' },
    { path: '/admin/courses', title: '课程管理', icon: 'Notebook' },
    { path: '/admin/teachings', title: '开课管理', icon: 'Calendar' },
    { path: '/admin/semesters', title: '学期管理', icon: 'Clock' },
    { path: '/admin/scores', title: '成绩总览', icon: 'DataAnalysis' }
  ],
  TEACHER: [
    { path: '/teacher/courses', title: '我的课程', icon: 'Notebook' }
  ],
  STUDENT: [
    { path: '/student/scores', title: '我的成绩', icon: 'Histogram' },
    { path: '/student/schedule', title: '我的课表', icon: 'Calendar' }
  ]
}

const menus = computed(() => menuConfig[store.role] || [])
const roleText = computed(() => ({ ADMIN: '管理员', TEACHER: '教师', STUDENT: '学生' }[store.role] || ''))
const roleTagType = computed(() => ({ ADMIN: 'danger', TEACHER: 'warning', STUDENT: 'success' }[store.role] || 'info'))

const onCommand = async command => {
  if (command === 'logout') {
    await ElMessageBox.confirm('确定退出登录吗？', '提示', { type: 'warning' })
    store.logout()
    router.push('/login')
  } else if (command === 'profile') {
    router.push('/profile')
  }
}
</script>

<style scoped>
.layout { height: 100%; }
.aside {
  background: #001529;
  transition: width 0.2s;
  overflow-x: hidden;
}
.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  cursor: pointer;
  color: #fff;
}
.logo-text { font-size: 15px; font-weight: 600; white-space: nowrap; }
.menu { border-right: none; background: transparent; }
.menu :deep(.el-menu-item) { color: #bfcbd9; }
.menu :deep(.el-menu-item.is-active) { color: #fff; background: #409eff; }
.menu :deep(.el-menu-item:hover) { background: #0c2b4d; }
.header {
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  padding: 0 16px;
  height: 60px;
}
.header-left { display: flex; align-items: center; gap: 12px; }
.menu-toggle { font-size: 20px; cursor: pointer; }
.page-title { font-size: 16px; font-weight: 600; }
.header-right { display: flex; align-items: center; gap: 12px; }
.user-info { display: flex; align-items: center; gap: 8px; cursor: pointer; }
.avatar { background: #409eff; color: #fff; font-weight: 600; }
.main { padding: 16px; overflow-y: auto; }
</style>
