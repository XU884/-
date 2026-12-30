<template>
  <div class="page-card">
    <div class="toolbar">
      <span style="font-weight: 600">我的课表</span>
      <div class="spacer" />
      <el-select v-model="semesterId" style="width: 180px" @change="load">
        <el-option label="全部学期" :value="null" />
        <el-option v-for="s in semesters" :key="s.id" :label="s.name" :value="s.id" />
      </el-select>
    </div>
    <el-table :data="rows" stripe>
      <el-table-column prop="semesterName" label="学期" min-width="110" />
      <el-table-column prop="courseCode" label="课程编号" min-width="90" />
      <el-table-column prop="courseName" label="课程名称" min-width="160" />
      <el-table-column prop="teacherName" label="授课教师" min-width="100" />
      <el-table-column prop="teacherTitle" label="职称" width="80" />
      <el-table-column prop="credit" label="学分" width="60" />
      <el-table-column prop="hours" label="学时" width="70" />
      <el-table-column prop="courseType" label="性质" width="70" />
      <el-table-column prop="examType" label="考核" width="70" />
    </el-table>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { getMySchedule, getSemesters } from '../../api'

const rows = ref([])
const semesters = ref([])
const semesterId = ref(null)

const load = async () => {
  rows.value = await getMySchedule(semesterId.value)
}

onMounted(async () => {
  semesters.value = await getSemesters()
  const current = semesters.value.find(s => s.isCurrent)
  semesterId.value = current ? current.id : null
  load()
})
</script>
