<template>
  <div class="page-card">
    <div class="toolbar">
      <div class="spacer" />
      <el-button type="primary" :icon="Plus" @click="openDialog()">新增学期</el-button>
    </div>

    <el-table :data="rows" stripe>
      <el-table-column prop="id" label="ID" width="70" />
      <el-table-column prop="name" label="学期名称" min-width="150" />
      <el-table-column prop="startDate" label="开始日期" min-width="120" />
      <el-table-column prop="endDate" label="结束日期" min-width="120" />
      <el-table-column label="当前学期" width="100">
        <template #default="{ row }">
          <el-tag v-if="row.isCurrent" type="success">当前学期</el-tag>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="220" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="openDialog(row)">编辑</el-button>
          <el-button v-if="!row.isCurrent" size="small" type="success" @click="setCurrent(row)">设为当前</el-button>
          <el-button size="small" type="danger" @click="onDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑学期' : '新增学期'" width="440px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="学期名称" prop="name">
          <el-input v-model="form.name" placeholder="如 2026-2027-1" />
        </el-form-item>
        <el-form-item label="开始日期">
          <el-date-picker v-model="form.startDate" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="结束日期">
          <el-date-picker v-model="form.endDate" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="当前学期">
          <el-switch v-model="form.isCurrent" />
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
import { listSemestersAdmin, createSemester, updateSemester, deleteSemester } from '../../api'

const rows = ref([])
const dialogVisible = ref(false)
const formRef = ref()
const form = reactive({ id: null, name: '', startDate: '', endDate: '', isCurrent: false })

const rules = { name: [{ required: true, message: '请输入学期名称', trigger: 'blur' }] }

const load = async () => { rows.value = await listSemestersAdmin() }

const openDialog = row => {
  Object.assign(form, row ? { ...row } : { id: null, name: '', startDate: '', endDate: '', isCurrent: false })
  dialogVisible.value = true
}

const onSave = async () => {
  await formRef.value.validate()
  if (form.id) await updateSemester(form.id, form)
  else await createSemester(form)
  ElMessage.success('保存成功')
  dialogVisible.value = false
  load()
}

const setCurrent = async row => {
  await ElMessageBox.confirm(`确定将「${row.name}」设为当前学期吗？`, '提示', { type: 'warning' })
  await updateSemester(row.id, { ...row, isCurrent: true })
  ElMessage.success('设置成功')
  load()
}

const onDelete = async row => {
  await ElMessageBox.confirm(`确定删除学期「${row.name}」吗？`, '警告', { type: 'warning' })
  await deleteSemester(row.id)
  ElMessage.success('删除成功')
  load()
}

onMounted(load)
</script>
