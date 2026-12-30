<template>
  <div class="login-page">
    <div class="login-card">
      <div class="login-header">
        <el-icon :size="44" color="#409eff"><School /></el-icon>
        <h1>大学成绩管理系统</h1>
        <p>University Grade Management System</p>
      </div>
      <el-form ref="formRef" :model="form" :rules="rules" size="large" @keyup.enter="onSubmit">
        <el-form-item prop="username">
          <el-input v-model="form.username" placeholder="用户名（学号 / 工号 / admin）" :prefix-icon="User" />
        </el-form-item>
        <el-form-item prop="password">
          <el-input v-model="form.password" type="password" placeholder="密码" show-password :prefix-icon="Lock" />
        </el-form-item>
        <el-button type="primary" size="large" class="login-btn" :loading="loading" @click="onSubmit">
          登 录
        </el-button>
      </el-form>
      <el-divider>演示账号（点击填充）</el-divider>
      <div class="demo-accounts">
        <el-tag v-for="acc in demoAccounts" :key="acc.username" class="demo-tag" effect="plain"
                @click="fill(acc)">
          {{ acc.label }}
        </el-tag>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import { useUserStore } from '../store/user'

const store = useUserStore()
const router = useRouter()
const formRef = ref()
const loading = ref(false)
const form = reactive({ username: '', password: '' })

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const demoAccounts = [
  { label: '管理员 admin / admin123', username: 'admin', password: 'admin123' },
  { label: '教师 T2023001 / 123456', username: 'T2023001', password: '123456' },
  { label: '学生 2023010101 / 123456', username: '2023010101', password: '123456' }
]

const roleHome = { ADMIN: '/admin/dashboard', TEACHER: '/teacher/courses', STUDENT: '/student/scores' }

const fill = acc => {
  form.username = acc.username
  form.password = acc.password
}

const onSubmit = async () => {
  await formRef.value.validate()
  loading.value = true
  try {
    const user = await store.login(form.username, form.password)
    ElMessage.success(`欢迎回来，${user.realName}`)
    router.push(roleHome[user.role] || '/home')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #1c3faa 0%, #2d6fe0 40%, #4facfe 100%);
  padding: 16px;
}
.login-card {
  width: 400px;
  max-width: 100%;
  background: #fff;
  border-radius: 12px;
  padding: 36px 32px 28px;
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.25);
}
.login-header { text-align: center; margin-bottom: 26px; }
.login-header h1 { font-size: 22px; margin: 10px 0 4px; color: #303133; }
.login-header p { font-size: 12px; color: #909399; margin: 0; }
.login-btn { width: 100%; }
.demo-accounts { display: flex; flex-direction: column; gap: 8px; }
.demo-tag { cursor: pointer; justify-content: center; padding: 10px 0; }
</style>
