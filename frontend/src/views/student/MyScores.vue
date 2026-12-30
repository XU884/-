<template>
  <div>
    <el-row :gutter="12">
      <el-col :xs="12" :sm="6" style="margin-bottom: 12px">
        <div class="stat-card" style="background: linear-gradient(135deg,#409eff,#66b1ff)">
          <el-icon class="icon"><Medal /></el-icon>
          <div><div class="value">{{ result?.semesterGpa ?? '-' }}</div><div class="label">本学期绩点</div></div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6" style="margin-bottom: 12px">
        <div class="stat-card" style="background: linear-gradient(135deg,#67c23a,#95d475)">
          <el-icon class="icon"><TrendCharts /></el-icon>
          <div><div class="value">{{ result?.totalGpa ?? '-' }}</div><div class="label">总平均绩点</div></div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6" style="margin-bottom: 12px">
        <div class="stat-card" style="background: linear-gradient(135deg,#e6a23c,#eebe77)">
          <el-icon class="icon"><Collection /></el-icon>
          <div><div class="value">{{ result?.earnedCredit ?? '-' }} / {{ result?.totalCredit ?? '-' }}</div><div class="label">已获学分 / 总学分</div></div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6" style="margin-bottom: 12px">
        <div class="stat-card" :style="{ background: result && result.failedCount > 0 ? 'linear-gradient(135deg,#f56c6c,#f89898)' : 'linear-gradient(135deg,#909399,#b1b3b8)' }">
          <el-icon class="icon"><Warning /></el-icon>
          <div><div class="value">{{ result?.failedCount ?? 0 }}</div><div class="label">不及格科目</div></div>
        </div>
      </el-col>
    </el-row>

    <div class="page-card">
      <div class="toolbar">
        <span style="font-weight: 600">成绩单</span>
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
        <el-table-column prop="credit" label="学分" width="60" />
        <el-table-column prop="courseType" label="性质" width="70" />
        <el-table-column prop="usualScore" label="平时" width="70" />
        <el-table-column prop="expScore" label="实验" width="70" class="hide-on-mobile" />
        <el-table-column prop="finalScore" label="期末" width="70" />
        <el-table-column label="补考" width="80" class="hide-on-mobile">
          <template #default="{ row }">
            <span v-if="row.makeupScore !== null">{{ row.makeupScore }}</span>
            <span v-else style="color: #c0c4cc">—</span>
          </template>
        </el-table-column>
        <el-table-column label="重修" width="80" class="hide-on-mobile">
          <template #default="{ row }">
            <span v-if="row.retakeScore !== null">{{ row.retakeScore }}</span>
            <span v-else style="color: #c0c4cc">—</span>
          </template>
        </el-table-column>
        <el-table-column label="总评" width="110">
          <template #default="{ row }">
            <span :class="{ 'gpa-fail': row.totalScore < 60 }">{{ row.totalScore }}</span>
            <el-tag v-if="row.remark" size="small" type="warning" style="margin-left: 4px">{{ row.remark }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="point" label="绩点" width="70" />
      </el-table>
      <div style="margin-top: 14px">
        <div class="chart-title">各学期绩点趋势</div>
        <div ref="chartRef" class="chart" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import * as echarts from 'echarts'
import { getMyScores, getGpaTrend, getSemesters } from '../../api'

const result = ref(null)
const rows = ref([])
const semesters = ref([])
const semesterId = ref(null)
const chartRef = ref()
let chart = null

const onResize = () => chart?.resize()

const renderChart = async () => {
  const trend = await getGpaTrend()
  chart = echarts.init(chartRef.value)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 30, top: 30, bottom: 30 },
    xAxis: { type: 'category', data: trend.map(t => t.semesterName) },
    yAxis: { type: 'value', min: 0, max: 4, name: '绩点' },
    series: [{
      type: 'line',
      smooth: true,
      symbolSize: 8,
      itemStyle: { color: '#409eff' },
      areaStyle: { opacity: 0.15 },
      data: trend.map(t => t.gpa)
    }]
  })
}

const load = async () => {
  const data = await getMyScores(semesterId.value)
  result.value = data
  rows.value = data.rows
}

onMounted(async () => {
  semesters.value = await getSemesters()
  const current = semesters.value.find(s => s.isCurrent)
  semesterId.value = current ? current.id : null
  await load()
  window.addEventListener('resize', onResize)
  renderChart()
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onResize)
  chart?.dispose()
})
</script>

<style scoped>
.chart { height: 240px; }
.chart-title { font-weight: 600; margin-bottom: 8px; }
</style>
