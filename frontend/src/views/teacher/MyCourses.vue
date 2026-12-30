<template>
  <div>
    <el-alert v-if="!rows.length && !loading" title="暂无教学任务" type="info" :closable="false"
              description="请联系管理员在「开课管理」中为您分配教学任务" show-icon style="margin-bottom: 12px" />
    <el-row :gutter="12">
      <el-col v-for="t in rows" :key="t.id" :xs="24" :sm="12" :md="8" :lg="6" style="margin-bottom: 12px">
        <el-card shadow="hover" class="course-card">
          <div class="course-name">{{ t.courseName }}</div>
          <div class="course-meta">
            <el-tag size="small" type="info">{{ t.courseCode }}</el-tag>
            <el-tag size="small">{{ t.clazzName }}</el-tag>
            <el-tag size="small" :type="statusType(t.status)">{{ statusText(t.status) }}</el-tag>
          </div>
          <div class="course-desc">
            {{ t.semesterName }} · 学分 {{ t.credit }} · {{ t.courseType }} · {{ t.examType }}
          </div>
          <div class="course-desc">成绩进度：{{ t.scoreCount }}/{{ t.studentCount }}</div>
          <div class="course-actions">
            <el-button size="small" type="primary" @click="$router.push(`/teacher/entry/${t.id}`)">成绩录入</el-button>
            <el-button size="small" @click="$router.push(`/teacher/stats/${t.id}`)">统计分析</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { getMyTeachings } from '../../api'

const rows = ref([])
const loading = ref(false)

const statusText = s => ({ OPEN: '录入中', SUBMITTED: '已提交', PUBLISHED: '已发布' }[s] || s)
const statusType = s => ({ OPEN: 'info', SUBMITTED: 'warning', PUBLISHED: 'success' }[s] || 'info')

onMounted(async () => {
  loading.value = true
  try {
    rows.value = await getMyTeachings()
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.course-card { min-height: 190px; }
.course-name { font-size: 17px; font-weight: 600; margin-bottom: 10px; }
.course-meta { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 10px; }
.course-desc { font-size: 13px; color: #909399; margin-bottom: 6px; }
.course-actions { margin-top: 12px; display: flex; gap: 8px; }
</style>
