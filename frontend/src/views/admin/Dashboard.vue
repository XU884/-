<template>
  <div>
    <el-row :gutter="12">
      <el-col v-for="card in cards" :key="card.label" :xs="12" :sm="8" :md="8" :lg="4" style="margin-bottom: 12px">
        <div class="stat-card" :style="{ background: card.color }">
          <el-icon class="icon"><component :is="card.icon" /></el-icon>
          <div>
            <div class="value">{{ card.value }}</div>
            <div class="label">{{ card.label }}</div>
          </div>
        </div>
      </el-col>
    </el-row>
    <el-row :gutter="12">
      <el-col :xs="24" :md="10" style="margin-bottom: 12px">
        <div class="page-card">
          <div class="chart-title">各学院学生人数分布</div>
          <div ref="pieRef" class="chart" />
        </div>
      </el-col>
      <el-col :xs="24" :md="14">
        <div class="page-card">
          <div class="chart-title">本学期已发布成绩分数段分布</div>
          <div ref="barRef" class="chart" />
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import * as echarts from 'echarts'
import { getStats } from '../../api'

const stats = ref(null)
const pieRef = ref()
const barRef = ref()
let pieChart = null
let barChart = null

const cards = computed(() => {
  const s = stats.value
  if (!s) return []
  return [
    { label: '学生总数', value: s.studentCount, icon: 'User', color: 'linear-gradient(135deg,#409eff,#66b1ff)' },
    { label: '教师总数', value: s.teacherCount, icon: 'Avatar', color: 'linear-gradient(135deg,#67c23a,#95d475)' },
    { label: '开设课程', value: s.courseCount, icon: 'Notebook', color: 'linear-gradient(135deg,#e6a23c,#eebe77)' },
    { label: '行政班级', value: s.clazzCount, icon: 'School', color: 'linear-gradient(135deg,#f56c6c,#f89898)' },
    { label: '开课任务', value: s.teachingCount, icon: 'Calendar', color: 'linear-gradient(135deg,#909399,#b1b3b8)' },
    { label: '成绩记录', value: s.scoreCount, icon: 'DataAnalysis', color: 'linear-gradient(135deg,#9c27b0,#ba68c8)' }
  ]
})

const onResize = () => {
  pieChart?.resize()
  barChart?.resize()
}

onMounted(async () => {
  stats.value = await getStats()
  window.addEventListener('resize', onResize)
  renderCharts()
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onResize)
  pieChart?.dispose()
  barChart?.dispose()
})

const renderCharts = () => {
  pieChart = echarts.init(pieRef.value)
  pieChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} 人 ({d}%)' },
    legend: { bottom: 0, type: 'scroll' },
    series: [{
      type: 'pie',
      radius: ['35%', '62%'],
      center: ['50%', '45%'],
      label: { formatter: '{b}\n{c}人' },
      data: stats.value.collegeDist.map(i => ({ name: i.name, value: i.count }))
    }]
  })
  barChart = echarts.init(barRef.value)
  barChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 30, bottom: 30 },
    xAxis: { type: 'category', data: stats.value.scoreDist.map(i => i.range) },
    yAxis: { type: 'value', name: '人次' },
    series: [{
      type: 'bar',
      barWidth: '45%',
      itemStyle: { borderRadius: [4, 4, 0, 0] },
      data: stats.value.scoreDist.map(i => ({ value: i.count, itemStyle: i.range === '<60' ? { color: '#f56c6c' } : { color: '#409eff' } }))
    }]
  })
}
</script>

<style scoped>
.chart { height: 320px; }
.chart-title { font-weight: 600; margin-bottom: 8px; }
</style>
