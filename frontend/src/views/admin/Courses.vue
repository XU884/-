<template>
  <div class="page-card">
    <div class="toolbar">
      <el-select v-model="collegeFilter" placeholder="按开课学院筛选" clearable style="width: 220px">
        <el-option v-for="c in colleges" :key="c.id" :label="c.name" :value="c.id" />
      </el-select>
      <div class="spacer" />
      <el-button type="primary" :icon="Plus" @click="openDialog()">新增课程</el-button>
    </div>

    <el-table :data="filteredRows" stripe>
      <el-table-column prop="code" label="课程编号" min-width="100" />
      <el-table-column prop="name" label="课程名称" min-width="180" />
      <el-table-column prop="credit" label="学分" width="70" />
      <el-table-column prop="hours" label="学时" width="70" />
      <el-table-column prop="courseType" label="性质" width="80">
        <template #default="{ row }">
          <el-tag size="small" :type="row.courseType === '必修' ? 'primary' : row.courseType === '选修' ? 'warning' : 'info'">
            {{ row.courseType }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="examType" label="考核" width="70" />
      <el-table-column label="开课学院" min-width="170">
        <template #default="{ row }">{{ collegeName(row.collegeId) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="160" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="openDialog(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="onDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑课程' : '新增课程'" width="460px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="课程编号" prop="code">
          <el-input v-model="form.code" placeholder="如 C011" />
        </el-form-item>
        <el-form-item label="课程名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="学分" prop="credit">
          <el-input-number v-model="form.credit" :min="0.5" :max="10" :step="0.5" />
        </el-form-item>
        <el-form-item label="学时" prop="hours">
          <el-input-number v-model="form.hours" :min="8" :max="200" :step="8" />
        </el-form-item>
        <el-form-item label="课程性质">
          <el-select v-model="form.courseType" style="width: 100%">
            <el-option v-for="t in ['必修', '选修', '公共']" :key="t" :label="t" :value="t" />
          </el-select>
        </el-form-item>
        <el-form-item label="考核方式">
          <el-select v-model="form.examType" style="width: 100%">
            <el-option v-for="t in ['考试', '考查']" :key="t" :label="t" :value="t" />
          </el-select>
        </el-form-item>
        <el-form-item label="开课学院" prop="collegeId">
          <el-select v-model="form.collegeId" style="width: 100%">
            <el-option v-for="c in colleges" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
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
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { listCoursesAdmin, createCourse, updateCourse, deleteCourse, getColleges } from '../../api'

const rows = ref([])
const colleges = ref([])
const collegeFilter = ref(null)
const dialogVisible = ref(false)
const formRef = ref()
const form = reactive({ id: null, code: '', name: '', credit: 3, hours: 48, courseType: '必修', examType: '考试', collegeId: null })

const rules = {
  code: [{ required: true, message: '请输入课程编号', trigger: 'blur' }],
  name: [{ required: true, message: '请输入课程名称', trigger: 'blur' }],
  credit: [{ required: true, message: '请输入学分', trigger: 'blur' }],
  hours: [{ required: true, message: '请输入学时', trigger: 'blur' }],
  collegeId: [{ required: true, message: '请选择开课学院', trigger: 'change' }]
}

const filteredRows = computed(() =>
  collegeFilter.value ? rows.value.filter(r => r.collegeId === collegeFilter.value) : rows.value)
const collegeName = id => colleges.value.find(c => c.id === id)?.name || '-'

const load = async () => { rows.value = await listCoursesAdmin() }

const openDialog = row => {
  Object.assign(form, row
    ? { ...row }
    : { id: null, code: '', name: '', credit: 3, hours: 48, courseType: '必修', examType: '考试', collegeId: null })
  dialogVisible.value = true
}

const onSave = async () => {
  await formRef.value.validate()
  if (form.id) await updateCourse(form.id, form)
  else await createCourse(form)
  ElMessage.success('保存成功')
  dialogVisible.value = false
  load()
}

const onDelete = async row => {
  await ElMessageBox.confirm(`确定删除课程「${row.name}」吗？`, '警告', { type: 'warning' })
  await deleteCourse(row.id)
  ElMessage.success('删除成功')
  load()
}

onMounted(async () => {
  colleges.value = await getColleges()
  load()
})
</script>
