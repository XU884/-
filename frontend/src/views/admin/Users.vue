<template>
  <div class="page-card">
    <div class="toolbar">
      <el-radio-group v-model="role" @change="onSearch">
        <el-radio-button value="STUDENT">学生</el-radio-button>
        <el-radio-button value="TEACHER">教师</el-radio-button>
        <el-radio-button value="ADMIN">管理员</el-radio-button>
      </el-radio-group>
      <el-input v-model="keyword" placeholder="搜索用户名 / 姓名" clearable style="width: 220px"
                :prefix-icon="Search" @keyup.enter="onSearch" @clear="onSearch" />
      <el-button type="primary" :icon="Search" @click="onSearch">查询</el-button>
      <div class="spacer" />
      <el-button type="primary" :icon="Plus" @click="openDialog()">新增{{ roleText }}</el-button>
    </div>

    <el-table :data="rows" v-loading="loading" stripe>
      <el-table-column v-if="role === 'STUDENT'" prop="studentNo" label="学号" min-width="110" />
      <el-table-column v-if="role === 'TEACHER'" prop="teacherNo" label="工号" min-width="100" />
      <el-table-column v-if="role === 'ADMIN'" prop="username" label="用户名" min-width="100" />
      <el-table-column prop="realName" label="姓名" min-width="90" />
      <el-table-column v-if="role === 'STUDENT'" prop="gender" label="性别" width="60" />
      <el-table-column v-if="role === 'STUDENT'" prop="clazzName" label="班级" min-width="100" />
      <el-table-column v-if="role === 'TEACHER'" prop="title" label="职称" min-width="90" />
      <el-table-column prop="collegeName" label="学院" min-width="150" />
      <el-table-column prop="phone" label="手机" min-width="110" class="hide-on-mobile" />
      <el-table-column prop="createdAt" label="创建时间" min-width="140" class="hide-on-mobile" />
      <el-table-column label="状态" width="80">
        <template #default="{ row }">
          <el-switch :model-value="row.enabled" @change="v => onToggle(row, v)" />
        </template>
      </el-table-column>
      <el-table-column label="操作" width="230" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="openDialog(row)">编辑</el-button>
          <el-button size="small" type="warning" @click="onReset(row)">重置密码</el-button>
          <el-button size="small" type="danger" @click="onDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div style="margin-top: 14px; display: flex; justify-content: flex-end">
      <el-pagination v-model:current-page="page" v-model:page-size="size" :total="total"
                     :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next"
                     @current-change="load" @size-change="load" />
    </div>

    <el-dialog v-model="dialogVisible" :title="(form.id ? '编辑' : '新增') + roleText" width="520px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="90px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" :disabled="!!form.id" placeholder="登录用户名" />
        </el-form-item>
        <el-form-item v-if="!form.id" label="初始密码" prop="password">
          <el-input v-model="form.password" placeholder="默认 123456" />
        </el-form-item>
        <el-form-item label="姓名" prop="realName">
          <el-input v-model="form.realName" />
        </el-form-item>
        <template v-if="role === 'STUDENT'">
          <el-form-item label="学号" prop="studentNo">
            <el-input v-model="form.studentNo" placeholder="如 2024010101" />
          </el-form-item>
          <el-form-item label="学院">
            <el-select v-model="form.collegeId" placeholder="选择学院" style="width: 100%" @change="onCollegeChange">
              <el-option v-for="c in colleges" :key="c.id" :label="c.name" :value="c.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="专业">
            <el-select v-model="form.majorId" placeholder="选择专业" style="width: 100%" @change="onMajorChange">
              <el-option v-for="m in majors" :key="m.id" :label="m.name" :value="m.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="班级" prop="clazzId">
            <el-select v-model="form.clazzId" placeholder="选择班级" style="width: 100%">
              <el-option v-for="c in classes" :key="c.id" :label="c.name" :value="c.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="性别">
            <el-radio-group v-model="form.gender">
              <el-radio value="男">男</el-radio>
              <el-radio value="女">女</el-radio>
            </el-radio-group>
          </el-form-item>
        </template>
        <template v-if="role === 'TEACHER'">
          <el-form-item label="工号" prop="teacherNo">
            <el-input v-model="form.teacherNo" placeholder="如 T2024001" />
          </el-form-item>
          <el-form-item label="职称">
            <el-select v-model="form.title" style="width: 100%">
              <el-option v-for="t in ['教授', '副教授', '讲师', '助教']" :key="t" :label="t" :value="t" />
            </el-select>
          </el-form-item>
          <el-form-item label="所属学院" prop="collegeId">
            <el-select v-model="form.collegeId" placeholder="选择学院" style="width: 100%">
              <el-option v-for="c in colleges" :key="c.id" :label="c.name" :value="c.id" />
            </el-select>
          </el-form-item>
        </template>
        <el-form-item label="手机号">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="onSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import {
  getUserPage, createUser, updateUser, deleteUser, resetPassword, setUserEnabled,
  getColleges, getMajors, getClasses
} from '../../api'

const role = ref('STUDENT')
const keyword = ref('')
const rows = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const loading = ref(false)
const dialogVisible = ref(false)
const saving = ref(false)
const formRef = ref()
const colleges = ref([])
const majors = ref([])
const classes = ref([])

const roleText = ref('学生')
const roleMap = { STUDENT: '学生', TEACHER: '教师', ADMIN: '管理员' }

const emptyForm = () => ({
  id: null, username: '', password: '', realName: '', studentNo: '',
  collegeId: null, majorId: null, clazzId: null, gender: '男',
  teacherNo: '', title: '讲师', phone: '', email: ''
})
const form = reactive(emptyForm())

const formRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  realName: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  studentNo: [{ required: true, message: '请输入学号', trigger: 'blur' }],
  clazzId: [{ required: true, message: '请选择班级', trigger: 'change' }],
  teacherNo: [{ required: true, message: '请输入工号', trigger: 'blur' }],
  collegeId: [{ required: true, message: '请选择学院', trigger: 'change' }]
}

const load = async () => {
  loading.value = true
  try {
    const data = await getUserPage({ role: role.value, keyword: keyword.value, page: page.value, size: size.value })
    rows.value = data.rows
    total.value = data.total
  } finally {
    loading.value = false
  }
}

const onSearch = () => {
  roleText.value = roleMap[role.value]
  page.value = 1
  load()
}

const onCollegeChange = async () => {
  form.majorId = null
  form.clazzId = null
  classes.value = []
  if (form.collegeId) majors.value = await getMajors(form.collegeId)
}

const onMajorChange = async () => {
  form.clazzId = null
  if (form.majorId) classes.value = await getClasses(form.majorId)
}

const openDialog = async row => {
  Object.assign(form, emptyForm())
  await loadOptions()
  if (row) {
    Object.assign(form, {
      id: row.id, username: row.username, realName: row.realName,
      studentNo: row.studentNo, clazzId: undefined, gender: row.gender || '男',
      teacherNo: row.teacherNo, title: row.title, collegeId: row.collegeId,
      phone: row.phone, email: row.email
    })
    if (role.value === 'STUDENT') {
      form.clazzId = findClazzIdByName(row.clazzName)
    }
  }
  dialogVisible.value = true
}

const loadOptions = async () => {
  colleges.value = await getColleges()
  majors.value = role.value === 'STUDENT' ? await getMajors() : []
  classes.value = role.value === 'STUDENT' ? await getClasses() : []
}

const findClazzIdByName = name => {
  if (!name) return null
  const hit = classes.value.find(c => c.name === name)
  if (hit) return hit.id
  return null
}

const onSave = async () => {
  await formRef.value.validate()
  saving.value = true
  try {
    const payload = { ...form, role: role.value }
    if (form.id) {
      await updateUser(form.id, payload)
      ElMessage.success('修改成功')
    } else {
      await createUser(payload)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    load()
  } finally {
    saving.value = false
  }
}

const onToggle = async (row, value) => {
  await setUserEnabled(row.id, value)
  ElMessage.success(value ? '已启用' : '已禁用')
  load()
}

const onReset = async row => {
  await ElMessageBox.confirm(`确定将 ${row.realName} 的密码重置为 123456 吗？`, '提示', { type: 'warning' })
  await resetPassword(row.id)
  ElMessage.success('密码已重置为 123456')
}

const onDelete = async row => {
  await ElMessageBox.confirm(`确定删除用户「${row.realName}」吗？删除后不可恢复。`, '警告', { type: 'warning' })
  await deleteUser(row.id)
  ElMessage.success('删除成功')
  load()
}

onMounted(() => {
  roleText.value = roleMap[role.value]
  load()
})
</script>
