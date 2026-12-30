<template>
  <div class="page-card">
    <div class="toolbar">
      <el-select v-model="semesterId" placeholder="按学期筛选" clearable style="width: 160px" @change="load">
        <el-option v-for="s in semesters" :key="s.id" :label="s.name" :value="s.id" />
      </el-select>
      <el-select v-model="courseId" placeholder="按课程筛选" clearable filterable style="width: 200px" @change="load">
        <el-option v-for="c in courses" :key="c.id" :label="`${c.name}（${c.code}）`" :value="c.id" />
      </el-select>
      <div class="spacer" />
      <el-button type="primary" :icon="Plus" @click="openDialog()">新增开课</el-button>
    </div>

    <el-table :data="rows" v-loading="loading" stripe>
      <el-table-column prop="courseName" label="课程" min-width="160" />
      <el-table-column prop="clazzName" label="班级" min-width="100" />
      <el-table-column prop="semesterName" label="学期" min-width="110" />
      <el-table-column prop="teacherName" label="授课教师" min-width="100" />
      <el-table-column prop="teacherTitle" label="职称" width="80" />
      <el-table-column label="权重(平时/实验/期末)" width="160">
        <template #default="{ row }">{{ weightText(row) }}</template>
      </el-table-column>
      <el-table-column label="状态" width="90">
        <template #default="{ row }">
          <el-tag size="small" :type="statusType(row.status)">{{ statusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="成绩进度" min-width="110" class="hide-on-mobile">
        <template #default="{ row }">{{ row.scoreCount }}/{{ row.studentCount }}</template>
      </el-table-column>
      <el-table-column label="操作" width="160" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="openDialog(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="onDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑开课任务' : '新增开课任务'" width="480px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
        <el-form-item label="课程" prop="courseId">
          <el-select v-model="form.courseId" filterable style="width: 100%">
            <el-option v-for="c in courses" :key="c.id" :label="`${c.name}（${c.code}）`" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="授课教师" prop="teacherId">
          <el-select v-model="form.teacherId" filterable style="width: 100%">
            <el-option v-for="t in teachers" :key="t.id" :label="`${t.name}（${t.title}）`" :value="t.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="授课班级" prop="clazzId">
          <el-select v-model="form.clazzId" filterable style="width: 100%">
            <el-option v-for="c in classes" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="学期" prop="semesterId">
          <el-select v-model="form.semesterId" style="width: 100%">
            <el-option v-for="s in semesters" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="平时成绩权重">
          <el-input-number v-model="form.usualWeight" :min="0" :max="1" :step="0.1" />
        </el-form-item>
        <el-form-item label="实验成绩权重">
          <el-input-number v-model="form.expWeight" :min="0" :max="1" :step="0.1" />
        </el-form-item>
        <el-form-item label="期末成绩权重">
          <el-input-number v-model="form.finalWeight" :min="0" :max="1" :step="0.1" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="onSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import {
  getTeachings, createTeaching, updateTeaching, deleteTeaching,
  getSemesters, getCourses, getClasses, getTeachers
} from '../../api'

const rows = ref([])
const loading = ref(false)
const semesters = ref([])
const courses = ref([])
const classes = ref([])
const teachers = ref([])
const semesterId = ref(null)
const courseId = ref(null)
const dialogVisible = ref(false)
const formRef = ref()
const form = reactive({
  id: null, courseId: null, teacherId: null, clazzId: null, semesterId: null,
  usualWeight: 0.2, expWeight: 0.2, finalWeight: 0.6
})

const rules = {
  courseId: [{ required: true, message: '请选择课程', trigger: 'change' }],
  teacherId: [{ required: true, message: '请选择教师', trigger: 'change' }],
  clazzId: [{ required: true, message: '请选择班级', trigger: 'change' }],
  semesterId: [{ required: true, message: '请选择学期', trigger: 'change' }]
}

const statusText = s => ({ OPEN: '录入中', SUBMITTED: '已提交', PUBLISHED: '已发布' }[s] || s)
const statusType = s => ({ OPEN: 'info', SUBMITTED: 'warning', PUBLISHED: 'success' }[s] || 'info')
const weightText = row => `${row.usualWeight * 100}% / ${row.expWeight * 100}% / ${row.finalWeight * 100}%`

const load = async () => {
  loading.value = true
  try {
    rows.value = await getTeachings({ semesterId: semesterId.value, courseId: courseId.value })
  } finally {
    loading.value = false
  }
}

const openDialog = row => {
  Object.assign(form, row
    ? {
        id: row.id, courseId: row.courseId, teacherId: row.teacherId, clazzId: row.clazzId,
        semesterId: row.semesterId, usualWeight: Number(row.usualWeight),
        expWeight: Number(row.expWeight), finalWeight: Number(row.finalWeight)
      }
    : { id: null, courseId: null, teacherId: null, clazzId: null, semesterId: null, usualWeight: 0.2, expWeight: 0.2, finalWeight: 0.6 })
  dialogVisible.value = true
}

const onSave = async () => {
  await formRef.value.validate()
  if (form.id) await updateTeaching(form.id, form)
  else await createTeaching(form)
  ElMessage.success('保存成功')
  dialogVisible.value = false
  load()
}

const onDelete = async row => {
  await ElMessageBox.confirm(`确定删除「${row.courseName} - ${row.clazzName}」的开课记录吗？已有成绩也会一并删除。`, '警告', { type: 'warning' })
  await deleteTeaching(row.id)
  ElMessage.success('删除成功')
  load()
}

onMounted(async () => {
  semesters.value = await getSemesters()
  courses.value = await getCourses()
  classes.value = await getClasses()
  teachers.value = await getTeachers()
  load()
})
</script>
