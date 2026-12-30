<template>
  <div>
    <div class="toolbar">
      <el-button :icon="ArrowLeft" @click="$router.back()">返回</el-button>
      <span v-if="info" style="font-weight: 600">{{ info }}</span>
    </div>

    <el-row :gutter="12" v-if="stats">
      <el-col :xs="12" :sm="8" :md="4" style="margin-bottom: 12px">
        <div class="stat-card" style="background: linear-gradient(135deg,#409eff,#66b1ff)">
          <el-icon class="icon"><DataLine /></el-icon>
          <div><div class="value">{{ stats.avg }}</div><div class="label">平均分</div></div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="8" :md="4" style="margin-bottom: 12px">
        <div class="stat-card" style="background: linear-gradient(135deg,#67c23a,#95d475)">
          <el-icon class="icon"><Top /></el-icon>
          <div><div class="value">{{ stats.max }}</div><div class="label">最高分</div></div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="8" :md="4" style="margin-bottom: 12px">
        <div class="stat-card" style="background: linear-gradient(135deg,#f56c6c,#f89898)">
          <el-icon class="icon"><Bottom /></el-icon>
          <div><div class="value">{{ stats.min }}</div><div class="label">最低分</div></div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="8" :md="4" style="margin-bottom: 12px">
        <div class="stat-card" style="background: linear-gradient(135deg,#e6a23c,#eebe77)">
          <el-icon class="icon"><CircleCheck /></el-icon>
          <div><div class="value">{{ stats.passRate }}%</div><div class="label">及格率</div></div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="8" :md="4" style="margin-bottom: 12px">
        <div class="stat-card" style="background: linear-gradient(135deg,#9c27b0,#ba68c8)">
          <el-icon class="icon"><Trophy /></el-icon>
          <div><div class="value">{{ stats.excellentRate }}%</div><div class="label">优秀率(≥90)</div></div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="8" :md="4" style="margin-bottom: 12px">
        <div class="stat-card" style="background: linear-gradient(135deg,#909399,#b1b3b8)">
          <el-icon class="icon"><User /></el-icon>
          <div><div class="value">{{ stats.scoreCount }}/{{ stats.studentCount }}</div><div class="label">已录入/班级人数</div></div>
        </div>
      </el-col>
    </el-row>

    <div class="page-card">
      <div class="chart-title">成绩分布直方图</div>
      <div ref="chartRef" class="chart" />
    </div>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import * as echarts from 'echarts'
import { ArrowLeft } from '@element-plus/icons-vue'
import { getMyTeachings, getTeachingStats } from '../../api'

const route = useRoute()
const teachingId = Number(route.params.id)
const stats = ref(null)
const info = ref('')
const chartRef = ref()
let chart = null

const onResize = () => chart?.resize()

const renderChart = () => {
  chart = echarts.init(chartRef.value)
  chart.setOption({
    tooltip: { trigger: 'axis', formatter: '{b} 分：{c} 人' },
    grid: { left: 40, right: 20, top: 30, bottom: 30 },
    xAxis: { type: 'category', data: stats.value.distribution.map(d => d.range) },
    yAxis: { type: 'value', minInterval: 1, name: '人数' },
    series: [{
      type: 'bar',
      barWidth: '45%',
      itemStyle: { borderRadius: [4, 4, 0, 0] },
      label: { show: true, position: 'top' },
      data: stats.value.distribution.map(d => ({
        value: d.count,
        itemStyle: d.range === '<60' ? { color: '#f56c6c' } : { color: '#409eff' }
      }))
    }]
  })
}

onMounted(async () => {
  const [teachings, s] = await Promise.all([getMyTeachings(), getTeachingStats(teachingId)])
  const t = teachings.find(x => x.id === teachingId)
  if (t) info.value = `${t.courseName}（${t.clazzName} · ${t.semesterName}）成绩统计分析`
  stats.value = s
  window.addEventListener('resize', onResize)
  renderChart()
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onResize)
  chart?.dispose()
})
</script>

<style scoped>
.chart { height: 340px; }
.chart-title { font-weight: 600; margin-bottom: 8px; }
</style>
