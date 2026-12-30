<template>
  <div class="page-card">
    <div class="toolbar">
      <el-select v-model="filters.semesterId" placeholder="学期" clearable style="width: 140px" @change="onSearch">
        <el-option v-for="s in semesters" :key="s.id" :label="s.name" :value="s.id" />
      </el-select>
      <el-select v-model="filters.collegeId" placeholder="学院" clearable style="width: 170px" @change="onSearch">
        <el-option v-for="c in colleges" :key="c.id" :label="c.name" :value="c.id" />
      </el-select>
      <el-select v-model="filters.clazzId" placeholder="班级" clearable filterable style="width: 120px" @change="onSearch">
        <el-option v-for="c in classes" :key="c.id" :label="c.name" :value="c.id" />
      </el-select>
      <el-select v-model="filters.courseId" placeholder="课程" clearable filterable style="width: 180px" @change="onSearch">
        <el-option v-for="c in courses" :key="c.id" :label="c.name" :value="c.id" />
      </el-select>
      <el-input v-model="filters.keyword" placeholder="学号 / 姓名" clearable style="width: 150px"
                :prefix-icon="Search" @keyup.enter="onSearch" @clear="onSearch" />
      <el-button type="primary" :icon="Search" @click="onSearch">查询</el-button>
    </div>

    <el-table :data="rows" v-loading="loading" stripe>
      <el-table-column prop="studentNo" label="学号" min-width="110" />
      <el-table-column prop="studentName" label="姓名" min-width="90" />
      <el-table-column prop="clazzName" label="班级" min-width="100" />
      <el-table-column prop="courseName" label="课程" min-width="150" />
      <el-table-column prop="semesterName" label="学期" min-width="110" />
      <el-table-column prop="usualScore" label="平时" width="70" />
      <el-table-column prop="expScore" label="实验" width="70" class="hide-on-mobile" />
      <el-table-column prop="finalScore" label="期末" width="70" />
      <el-table-column label="总评" width="80">
        <template #default="{ row }">
          <span :class="{ 'gpa-fail': row.totalScore < 60 }">{{ row.totalScore }}</span>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="90">
        <template #default="{ row }">
          <el-tag size="small" :type="statusType(row.status)">{{ statusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
    </el-table>

    <div style="margin-top: 14px; display: flex; justify-content: flex-end">
      <el-pagination v-model:current-page="page" v-model:page-size="size" :total="total"
                     :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next"
                     @current-change="load" @size-change="load" />
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Search } from '@element-plus/icons-vue'
import { getScorePage, getSemesters, getColleges, getClasses, getCourses } from '../../api'

const rows = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const loading = ref(false)
const semesters = ref([])
const colleges = ref([])
const classes = ref([])
const courses = ref([])
const filters = reactive({ semesterId: null, collegeId: null, clazzId: null, courseId: null, keyword: '' })

const statusText = s => ({ OPEN: '录入中', SUBMITTED: '已提交', PUBLISHED: '已发布' }[s] || s)
const statusType = s => ({ OPEN: 'info', SUBMITTED: 'warning', PUBLISHED: 'success' }[s] || 'info')

const load = async () => {
  loading.value = true
  try {
    const data = await getScorePage({ ...filters, page: page.value, size: size.value })
    rows.value = data.rows
    total.value = data.total
  } finally {
    loading.value = false
  }
}

const onSearch = () => {
  page.value = 1
  load()
}

onMounted(async () => {
  semesters.value = await getSemesters()
  colleges.value = await getColleges()
  classes.value = await getClasses()
  courses.value = await getCourses()
  load()
})
</script>
