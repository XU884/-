<template>
  <div class="page-card">
    <div class="toolbar">
      <el-button :icon="ArrowLeft" @click="$router.back()">返回</el-button>
      <div v-if="teaching">
        <b>{{ teaching.courseName }}</b>（{{ teaching.clazzName }} · {{ teaching.semesterName }}）
        <el-tag size="small" :type="statusType(teaching.status)" style="margin-left: 8px">
          {{ statusText(teaching.status) }}
        </el-tag>
        <span style="margin-left: 10px; color: #909399; font-size: 13px">
          权重：平时 {{ teaching.usualWeight * 100 }}% + 实验 {{ teaching.expWeight * 100 }}% + 期末 {{ teaching.finalWeight * 100 }}%
        </span>
      </div>
      <div class="spacer" />
      <template v-if="teaching && teaching.status !== 'PUBLISHED'">
        <el-button type="primary" :loading="saving" @click="saveDraft">保存</el-button>
        <el-button type="warning" :loading="saving" @click="saveAndSubmit">提交</el-button>
      </template>
      <template v-if="teaching && teaching.status === 'SUBMITTED'">
        <el-button type="success" :loading="saving" @click="publish">发布成绩</el-button>
        <el-button :loading="saving" @click="backToOpen">退回录入</el-button>
      </template>
      <template v-if="teaching && teaching.status === 'PUBLISHED'">
        <el-button type="primary" :loading="saving" @click="saveMakeup">保存补考/重修成绩</el-button>
      </template>
    </div>

    <el-alert v-if="teaching && teaching.status === 'PUBLISHED'" type="success" :closable="false"
              title="该教学班成绩已发布，正考成绩不可再修改；可为正考不及格的学生录入补考/重修成绩" show-icon style="margin-bottom: 12px" />
    <el-alert v-if="teaching && teaching.status === 'OPEN'" type="info" :closable="false"
              title="录入中状态可随时保存；全部录入完成后请提交并发布，发布后学生才能查看成绩" show-icon style="margin-bottom: 12px" />

    <el-table :data="rows" v-loading="loading" stripe border height="calc(100vh - 260px)">
      <el-table-column prop="studentNo" label="学号" width="120" fixed />
      <el-table-column prop="name" label="姓名" width="90" fixed />
      <el-table-column prop="gender" label="性别" width="60" />
      <el-table-column label="平时成绩" min-width="130">
        <template #default="{ row }">
          <el-input-number v-model="row.usualScore" :min="0" :max="100" :precision="1" size="small"
                           :disabled="locked" style="width: 110px" />
        </template>
      </el-table-column>
      <el-table-column v-if="teaching && Number(teaching.expWeight) > 0" label="实验成绩" min-width="130">
        <template #default="{ row }">
          <el-input-number v-model="row.expScore" :min="0" :max="100" :precision="1" size="small"
                           :disabled="locked" style="width: 110px" />
        </template>
      </el-table-column>
      <el-table-column label="期末成绩" min-width="130">
        <template #default="{ row }">
          <el-input-number v-model="row.finalScore" :min="0" :max="100" :precision="1" size="small"
                           :disabled="locked" style="width: 110px" />
        </template>
      </el-table-column>
      <el-table-column label="总评成绩" min-width="110">
        <template #default="{ row }">
          <b :class="{ 'gpa-fail': computedTotal(row) !== null && computedTotal(row) < 60 }">
            {{ computedTotal(row) }}
          </b>
        </template>
      </el-table-column>
      <el-table-column label="补考成绩" min-width="120">
        <template #default="{ row }">
          <el-input-number v-if="isFailed(row) && makeupEnabled" v-model="row.makeupScore" :min="0" :max="100"
                           :precision="1" size="small" style="width: 100px" />
          <span v-else>{{ row.makeupScore ?? '—' }}</span>
        </template>
      </el-table-column>
      <el-table-column label="重修成绩" min-width="120">
        <template #default="{ row }">
          <el-input-number v-if="isFailed(row) && makeupEnabled && !makeupPassed(row)" v-model="row.retakeScore"
                           :min="0" :max="100" :precision="1" size="small" style="width: 100px" />
          <span v-else>{{ row.retakeScore ?? '—' }}</span>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { getMyTeachings, getEntryRows, saveScores, changeTeachingStatus, saveMakeupScores } from '../../api'

const route = useRoute()
const teachingId = Number(route.params.id)
const teaching = ref(null)
const rows = ref([])
const loading = ref(false)
const saving = ref(false)

const locked = computed(() => teaching.value?.status !== 'OPEN')
const makeupEnabled = computed(() => teaching.value?.status === 'PUBLISHED')
const statusText = s => ({ OPEN: '录入中', SUBMITTED: '已提交', PUBLISHED: '已发布' }[s] || s)
const statusType = s => ({ OPEN: 'info', SUBMITTED: 'warning', PUBLISHED: 'success' }[s] || 'info')

// 正考总评不及格的学生才可录入补考/重修
const isFailed = row => row.totalScore !== null && row.totalScore !== undefined && Number(row.totalScore) < 60
const makeupPassed = row => row.makeupScore !== null && row.makeupScore !== undefined && Number(row.makeupScore) >= 60

const computedTotal = row => {
  if (teaching.value && row.finalScore === null && row.usualScore === null) return null
  const t = teaching.value
  const u = row.usualScore ?? 0
  const e = row.expScore ?? 0
  const f = row.finalScore ?? 0
  if (u === 0 && e === 0 && f === 0 && row.totalScore !== null && row.totalScore !== undefined && row.totalScore !== null) {
    return Number(row.totalScore)
  }
  return Math.round((Number(t.usualWeight) * u + Number(t.expWeight) * e + Number(t.finalWeight) * f) * 10) / 10
}

const load = async () => {
  loading.value = true
  try {
    const [teachings, entryRows] = await Promise.all([getMyTeachings(), getEntryRows(teachingId)])
    teaching.value = teachings.find(t => t.id === teachingId) || null
    rows.value = entryRows.map(r => ({
      ...r,
      usualScore: r.usualScore === null ? undefined : Number(r.usualScore),
      expScore: r.expScore === null ? undefined : Number(r.expScore),
      finalScore: r.finalScore === null ? undefined : Number(r.finalScore),
      makeupScore: r.makeupScore === null ? undefined : Number(r.makeupScore),
      retakeScore: r.retakeScore === null ? undefined : Number(r.retakeScore)
    }))
  } finally {
    loading.value = false
  }
}

const payload = () => rows.value.map(r => ({
  studentId: r.studentId,
  usualScore: r.usualScore ?? null,
  expScore: r.expScore ?? null,
  finalScore: r.finalScore ?? null
}))

const saveDraft = async () => {
  saving.value = true
  try {
    await saveScores(teachingId, { scores: payload() })
    ElMessage.success('成绩已保存')
    load()
  } finally {
    saving.value = false
  }
}

const saveAndSubmit = async () => {
  const filled = payload().filter(s => s.finalScore !== null || s.usualScore !== null).length
  if (filled < rows.value.length) {
    await ElMessageBox.confirm(`还有 ${rows.value.length - filled} 名学生未录入成绩，确定提交吗？`, '提示', { type: 'warning' })
  }
  saving.value = true
  try {
    await saveScores(teachingId, { scores: payload() })
    await changeTeachingStatus(teachingId, 'SUBMITTED')
    ElMessage.success('成绩已提交')
    load()
  } finally {
    saving.value = false
  }
}

const publish = async () => {
  await ElMessageBox.confirm('发布后成绩将对全部学生可见且不可修改，确定发布吗？', '发布确认', { type: 'warning' })
  saving.value = true
  try {
    await changeTeachingStatus(teachingId, 'PUBLISHED')
    ElMessage.success('成绩已发布')
    load()
  } finally {
    saving.value = false
  }
}

const backToOpen = async () => {
  await ElMessageBox.confirm('退回录入状态后可修改成绩，确定吗？', '提示', { type: 'warning' })
  saving.value = true
  try {
    await changeTeachingStatus(teachingId, 'OPEN')
    ElMessage.success('已退回录入状态')
    load()
  } finally {
    saving.value = false
  }
}

const makeupPayload = () => rows.value
  .filter(isFailed)
  .map(r => ({
    studentId: r.studentId,
    makeupScore: r.makeupScore ?? null,
    retakeScore: r.retakeScore ?? null
  }))

const saveMakeup = async () => {
  saving.value = true
  try {
    await saveMakeupScores(teachingId, { scores: makeupPayload() })
    ElMessage.success('补考/重修成绩已保存')
    load()
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>
