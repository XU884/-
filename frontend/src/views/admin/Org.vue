<template>
  <div class="page-card">
    <el-tabs v-model="tab">
      <!-- 学院 -->
      <el-tab-pane label="学院管理" name="college">
        <div class="toolbar">
          <div class="spacer" />
          <el-button type="primary" :icon="Plus" @click="openCollege()">新增学院</el-button>
        </div>
        <el-table :data="colleges" stripe>
          <el-table-column prop="id" label="ID" width="70" />
          <el-table-column prop="name" label="学院名称" min-width="200" />
          <el-table-column prop="dean" label="院长" min-width="120" />
          <el-table-column label="操作" width="160">
            <template #default="{ row }">
              <el-button size="small" @click="openCollege(row)">编辑</el-button>
              <el-button size="small" type="danger" @click="removeCollege(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- 专业 -->
      <el-tab-pane label="专业管理" name="major">
        <div class="toolbar">
          <el-select v-model="majorCollegeFilter" placeholder="按学院筛选" clearable style="width: 220px"
                     @change="loadMajors">
            <el-option v-for="c in colleges" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
          <div class="spacer" />
          <el-button type="primary" :icon="Plus" @click="openMajor()">新增专业</el-button>
        </div>
        <el-table :data="filteredMajors" stripe>
          <el-table-column prop="id" label="ID" width="70" />
          <el-table-column prop="name" label="专业名称" min-width="180" />
          <el-table-column label="所属学院" min-width="180">
            <template #default="{ row }">{{ collegeName(row.collegeId) }}</template>
          </el-table-column>
          <el-table-column label="操作" width="160">
            <template #default="{ row }">
              <el-button size="small" @click="openMajor(row)">编辑</el-button>
              <el-button size="small" type="danger" @click="removeMajor(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- 班级 -->
      <el-tab-pane label="班级管理" name="clazz">
        <div class="toolbar">
          <el-select v-model="clazzMajorFilter" placeholder="按专业筛选" clearable style="width: 220px"
                     @change="loadClasses">
            <el-option v-for="m in majors" :key="m.id" :label="m.name" :value="m.id" />
          </el-select>
          <div class="spacer" />
          <el-button type="primary" :icon="Plus" @click="openClazz()">新增班级</el-button>
        </div>
        <el-table :data="filteredClasses" stripe>
          <el-table-column prop="id" label="ID" width="70" />
          <el-table-column prop="name" label="班级名称" min-width="120" />
          <el-table-column label="所属专业" min-width="160">
            <template #default="{ row }">{{ majorName(row.majorId) }}</template>
          </el-table-column>
          <el-table-column prop="gradeYear" label="年级" width="80" />
          <el-table-column prop="counselor" label="辅导员" min-width="100" />
          <el-table-column label="操作" width="160">
            <template #default="{ row }">
              <el-button size="small" @click="openClazz(row)">编辑</el-button>
              <el-button size="small" type="danger" @click="removeClazz(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <!-- 学院对话框 -->
    <el-dialog v-model="collegeDialog" :title="collegeForm.id ? '编辑学院' : '新增学院'" width="420px">
      <el-form label-width="90px">
        <el-form-item label="学院名称" required>
          <el-input v-model="collegeForm.name" />
        </el-form-item>
        <el-form-item label="院长">
          <el-input v-model="collegeForm.dean" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="collegeDialog = false">取消</el-button>
        <el-button type="primary" @click="saveCollege">保存</el-button>
      </template>
    </el-dialog>

    <!-- 专业对话框 -->
    <el-dialog v-model="majorDialog" :title="majorForm.id ? '编辑专业' : '新增专业'" width="420px">
      <el-form label-width="90px">
        <el-form-item label="专业名称" required>
          <el-input v-model="majorForm.name" />
        </el-form-item>
        <el-form-item label="所属学院" required>
          <el-select v-model="majorForm.collegeId" style="width: 100%">
            <el-option v-for="c in colleges" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="majorDialog = false">取消</el-button>
        <el-button type="primary" @click="saveMajor">保存</el-button>
      </template>
    </el-dialog>

    <!-- 班级对话框 -->
    <el-dialog v-model="clazzDialog" :title="clazzForm.id ? '编辑班级' : '新增班级'" width="420px">
      <el-form label-width="90px">
        <el-form-item label="班级名称" required>
          <el-input v-model="clazzForm.name" placeholder="如：计科2501" />
        </el-form-item>
        <el-form-item label="所属专业" required>
          <el-select v-model="clazzForm.majorId" style="width: 100%">
            <el-option v-for="m in majors" :key="m.id" :label="m.name" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="年级" required>
          <el-input-number v-model="clazzForm.gradeYear" :min="2000" :max="2100" />
        </el-form-item>
        <el-form-item label="辅导员">
          <el-input v-model="clazzForm.counselor" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="clazzDialog = false">取消</el-button>
        <el-button type="primary" @click="saveClazz">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import {
  listColleges, createCollege, updateCollege, deleteCollege,
  listMajors, createMajor, updateMajor, deleteMajor,
  listClasses, createClazz, updateClazz, deleteClazz
} from '../../api'

const tab = ref('college')
const colleges = ref([])
const majors = ref([])
const classes = ref([])
const majorCollegeFilter = ref(null)
const clazzMajorFilter = ref(null)

const collegeDialog = ref(false)
const majorDialog = ref(false)
const clazzDialog = ref(false)
const collegeForm = reactive({ id: null, name: '', dean: '' })
const majorForm = reactive({ id: null, name: '', collegeId: null })
const clazzForm = reactive({ id: null, name: '', majorId: null, gradeYear: 2025, counselor: '' })

const filteredMajors = computed(() =>
  majorCollegeFilter.value ? majors.value.filter(m => m.collegeId === majorCollegeFilter.value) : majors.value)
const filteredClasses = computed(() =>
  clazzMajorFilter.value ? classes.value.filter(c => c.majorId === clazzMajorFilter.value) : classes.value)

const collegeName = id => colleges.value.find(c => c.id === id)?.name || '-'
const majorName = id => majors.value.find(m => m.id === id)?.name || '-'

const loadColleges = async () => { colleges.value = await listColleges() }
const loadMajors = async () => { majors.value = await listMajors() }
const loadClasses = async () => { classes.value = await listClasses() }

const openCollege = row => {
  Object.assign(collegeForm, row ? { id: row.id, name: row.name, dean: row.dean } : { id: null, name: '', dean: '' })
  collegeDialog.value = true
}
const saveCollege = async () => {
  if (!collegeForm.name) return ElMessage.warning('请输入学院名称')
  if (collegeForm.id) await updateCollege(collegeForm.id, collegeForm)
  else await createCollege(collegeForm)
  ElMessage.success('保存成功')
  collegeDialog.value = false
  loadColleges()
}
const removeCollege = async row => {
  await ElMessageBox.confirm(`确定删除学院「${row.name}」吗？`, '警告', { type: 'warning' })
  await deleteCollege(row.id)
  ElMessage.success('删除成功')
  loadColleges()
}

const openMajor = row => {
  Object.assign(majorForm, row ? { id: row.id, name: row.name, collegeId: row.collegeId }
    : { id: null, name: '', collegeId: null })
  majorDialog.value = true
}
const saveMajor = async () => {
  if (!majorForm.name || !majorForm.collegeId) return ElMessage.warning('请填写完整信息')
  if (majorForm.id) await updateMajor(majorForm.id, majorForm)
  else await createMajor(majorForm)
  ElMessage.success('保存成功')
  majorDialog.value = false
  loadMajors()
}
const removeMajor = async row => {
  await ElMessageBox.confirm(`确定删除专业「${row.name}」吗？`, '警告', { type: 'warning' })
  await deleteMajor(row.id)
  ElMessage.success('删除成功')
  loadMajors()
}

const openClazz = row => {
  Object.assign(clazzForm, row
    ? { id: row.id, name: row.name, majorId: row.majorId, gradeYear: row.gradeYear, counselor: row.counselor }
    : { id: null, name: '', majorId: null, gradeYear: 2025, counselor: '' })
  clazzDialog.value = true
}
const saveClazz = async () => {
  if (!clazzForm.name || !clazzForm.majorId || !clazzForm.gradeYear) return ElMessage.warning('请填写完整信息')
  if (clazzForm.id) await updateClazz(clazzForm.id, clazzForm)
  else await createClazz(clazzForm)
  ElMessage.success('保存成功')
  clazzDialog.value = false
  loadClasses()
}
const removeClazz = async row => {
  await ElMessageBox.confirm(`确定删除班级「${row.name}」吗？`, '警告', { type: 'warning' })
  await deleteClazz(row.id)
  ElMessage.success('删除成功')
  loadClasses()
}

onMounted(() => {
  loadColleges()
  loadMajors()
  loadClasses()
})
</script>
