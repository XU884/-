<template>
  <el-row :gutter="12">
    <el-col :xs="24" :md="10">
      <div class="page-card" style="margin-bottom: 12px">
        <div class="profile-head">
          <el-avatar :size="64" style="background: #409eff; font-size: 26px">
            {{ (store.realName || 'U').slice(0, 1) }}
          </el-avatar>
          <div>
            <div class="profile-name">{{ store.realName }}</div>
            <el-tag size="small" :type="roleTag">{{ roleText }}</el-tag>
          </div>
        </div>
        <el-descriptions :column="1" border style="margin-top: 16px">
          <el-descriptions-item label="用户名">{{ user?.username }}</el-descriptions-item>
          <el-descriptions-item v-if="user?.studentNo" label="学号">{{ user.studentNo }}</el-descriptions-item>
          <el-descriptions-item v-if="user?.teacherNo" label="工号">{{ user.teacherNo }}</el-descriptions-item>
          <el-descriptions-item v-if="user?.clazzName" label="班级">{{ user.clazzName }}</el-descriptions-item>
          <el-descriptions-item v-if="user?.title" label="职称">{{ user.title }}</el-descriptions-item>
          <el-descriptions-item v-if="user?.collegeName" label="学院">{{ user.collegeName }}</el-descriptions-item>
          <el-descriptions-item label="手机号">{{ user?.phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ user?.email || '-' }}</el-descriptions-item>
        </el-descriptions>
      </div>
    </el-col>
    <el-col :xs="24" :md="14">
      <div class="page-card">
        <div style="font-weight: 600; margin-bottom: 16px">修改密码</div>
        <el-form ref="formRef" :model="form" :rules="rules" label-width="100px" style="max-width: 420px">
          <el-form-item label="原密码" prop="oldPassword">
            <el-input v-model="form.oldPassword" type="password" show-password />
          </el-form-item>
          <el-form-item label="新密码" prop="newPassword">
            <el-input v-model="form.newPassword" type="password" show-password />
          </el-form-item>
          <el-form-item label="确认新密码" prop="confirm">
            <el-input v-model="form.confirm" type="password" show-password />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="saving" @click="onSubmit">确认修改</el-button>
          </el-form-item>
        </el-form>
      </div>
    </el-col>
  </el-row>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { changePassword } from '../api'
import { useUserStore } from '../store/user'

const store = useUserStore()
const router = useRouter()
const formRef = ref()
const saving = ref(false)
const user = computed(() => store.user)

const form = reactive({ oldPassword: '', newPassword: '', confirm: '' })

const roleText = computed(() => ({ ADMIN: '管理员', TEACHER: '教师', STUDENT: '学生' }[store.role] || ''))
const roleTag = computed(() => ({ ADMIN: 'danger', TEACHER: 'warning', STUDENT: 'success' }[store.role] || 'info'))

const rules = {
  oldPassword: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不少于 6 位', trigger: 'blur' }
  ],
  confirm: [{
    validator: (rule, value, callback) => {
      if (value !== form.newPassword) callback(new Error('两次输入的新密码不一致'))
      else callback()
    },
    trigger: 'blur'
  }]
}

const onSubmit = async () => {
  await formRef.value.validate()
  saving.value = true
  try {
    await changePassword({ oldPassword: form.oldPassword, newPassword: form.newPassword })
    ElMessage.success('密码修改成功，请重新登录')
    store.logout()
    router.push('/login')
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.profile-head { display: flex; align-items: center; gap: 16px; }
.profile-name { font-size: 20px; font-weight: 600; margin-bottom: 6px; }
</style>
