import { createRouter, createWebHistory } from 'vue-router'
import { ElMessage } from 'element-plus'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/',
    component: () => import('../layout/Layout.vue'),
    redirect: '/home',
    children: [
      { path: 'home', component: () => import('../views/Home.vue'), meta: { title: '首页' } },
      // 管理员
      { path: 'admin/dashboard', component: () => import('../views/admin/Dashboard.vue'), meta: { roles: ['ADMIN'], title: '仪表盘' } },
      { path: 'admin/users', component: () => import('../views/admin/Users.vue'), meta: { roles: ['ADMIN'], title: '用户管理' } },
      { path: 'admin/org', component: () => import('../views/admin/Org.vue'), meta: { roles: ['ADMIN'], title: '学院专业班级' } },
      { path: 'admin/courses', component: () => import('../views/admin/Courses.vue'), meta: { roles: ['ADMIN'], title: '课程管理' } },
      { path: 'admin/teachings', component: () => import('../views/admin/Teachings.vue'), meta: { roles: ['ADMIN'], title: '开课管理' } },
      { path: 'admin/semesters', component: () => import('../views/admin/Semesters.vue'), meta: { roles: ['ADMIN'], title: '学期管理' } },
      { path: 'admin/scores', component: () => import('../views/admin/Scores.vue'), meta: { roles: ['ADMIN'], title: '成绩总览' } },
      // 教师
      { path: 'teacher/courses', component: () => import('../views/teacher/MyCourses.vue'), meta: { roles: ['TEACHER'], title: '我的课程' } },
      { path: 'teacher/entry/:id', component: () => import('../views/teacher/ScoreEntry.vue'), meta: { roles: ['TEACHER'], title: '成绩录入' } },
      { path: 'teacher/stats/:id', component: () => import('../views/teacher/ScoreStats.vue'), meta: { roles: ['TEACHER'], title: '成绩统计' } },
      // 学生
      { path: 'student/scores', component: () => import('../views/student/MyScores.vue'), meta: { roles: ['STUDENT'], title: '我的成绩' } },
      { path: 'student/schedule', component: () => import('../views/student/MySchedule.vue'), meta: { roles: ['STUDENT'], title: '我的课表' } },
      // 通用
      { path: 'profile', component: () => import('../views/Profile.vue'), meta: { title: '个人中心' } }
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/home' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const user = JSON.parse(localStorage.getItem('user') || 'null')
  if (to.path !== '/login' && !token) {
    next('/login')
    return
  }
  if (to.meta.roles && !to.meta.roles.includes(user?.role)) {
    ElMessage.warning('无权限访问该页面')
    next('/home')
    return
  }
  document.title = (to.meta.title ? to.meta.title + ' - ' : '') + '大学成绩管理系统'
  next()
})

export default router
