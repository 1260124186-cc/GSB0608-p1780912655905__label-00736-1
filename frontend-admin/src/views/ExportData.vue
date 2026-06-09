<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">数据导出</span>
    </div>

    <div class="card">
      <div class="card-title">导出配置</div>
      <el-form :model="exportForm" label-width="100px" style="max-width: 600px">
        <el-form-item label="导出格式">
          <el-radio-group v-model="exportForm.format">
            <el-radio value="excel">
              <el-icon><Document /></el-icon> Excel (.xlsx)
            </el-radio>
            <el-radio value="pdf">
              <el-icon><Printer /></el-icon> PDF
            </el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="统计周期">
          <el-radio-group v-model="exportForm.period">
            <el-radio-button value="week">周</el-radio-button>
            <el-radio-button value="month">月</el-radio-button>
            <el-radio-button value="quarter">季度</el-radio-button>
            <el-radio-button value="year">年</el-radio-button>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="年份">
          <el-date-picker v-model="exportForm.year" type="year" placeholder="选择年份"
            value-format="YYYY" style="width: 160px" />
        </el-form-item>

        <el-form-item v-if="exportForm.period === 'month'" label="月份">
          <el-select v-model="exportForm.month" placeholder="选择月份" clearable style="width: 160px">
            <el-option v-for="m in 12" :key="m" :label="`${m}月`" :value="m" />
          </el-select>
        </el-form-item>

        <el-form-item v-if="exportForm.period === 'quarter'" label="季度">
          <el-select v-model="exportForm.quarter" placeholder="选择季度" clearable style="width: 160px">
            <el-option v-for="q in 4" :key="q" :label="`Q${q}`" :value="q" />
          </el-select>
        </el-form-item>

        <el-form-item v-if="exportForm.period === 'week'" label="周次">
          <el-input-number v-model="exportForm.week_number" :min="1" :max="53"
            controls-position="right" style="width: 160px" />
        </el-form-item>

        <el-form-item label="团队筛选">
          <el-input v-model="exportForm.team" placeholder="可选，输入团队名" clearable style="width: 240px" />
        </el-form-item>

        <el-form-item label="导出字段">
          <el-checkbox-group v-model="exportForm.fields">
            <el-row :gutter="8">
              <el-col :span="8" v-for="field in fieldOptions" :key="field.value">
                <el-checkbox :value="field.value" :label="field.value" style="margin-bottom: 8px">
                  {{ field.label }}
                </el-checkbox>
              </el-col>
            </el-row>
          </el-checkbox-group>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" icon="Download" :loading="exporting"
            @click="handleExport">
            开始导出
          </el-button>
          <el-button icon="RefreshLeft" @click="resetForm">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 导出预览 -->
    <div class="card">
      <div class="card-title">数据预览</div>
      <el-button type="primary" style="margin-bottom: 12px" icon="Search" @click="loadPreview" :loading="previewLoading">
        搜索预览
      </el-button>
      <el-table :data="previewData" v-loading="previewLoading" stripe border style="width: 100%">
        <el-table-column prop="label" label="周期" min-width="140" fixed />
        <el-table-column label="JIRA处理" align="center">
          <el-table-column label="关闭" min-width="80" align="center">
            <template #default="{ row }">{{ row.jira.closed_count }}</template>
          </el-table-column>
          <el-table-column label="新增问题" min-width="90" align="center">
            <template #default="{ row }">{{ row.jira.new_issue_count }}</template>
          </el-table-column>
        </el-table-column>
        <el-table-column label="验收" align="center">
          <el-table-column label="用例" min-width="80" align="center">
            <template #default="{ row }">{{ row.acceptance.case_written_count }}</template>
          </el-table-column>
          <el-table-column label="问题" min-width="80" align="center">
            <template #default="{ row }">{{ row.acceptance.issue_found_count }}</template>
          </el-table-column>
        </el-table-column>
        <el-table-column label="报告" align="center">
          <el-table-column label="编写" min-width="70" align="center">
            <template #default="{ row }">{{ row.report.write_count }}</template>
          </el-table-column>
          <el-table-column label="修订" min-width="70" align="center">
            <template #default="{ row }">{{ row.report.revise_count }}</template>
          </el-table-column>
        </el-table-column>
        <el-table-column label="记录数" prop="record_count" min-width="80" align="center" />
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { saveAs } from 'file-saver'
import { exportApi, statisticsApi } from '@/api'

const fieldOptions = [
  { label: 'JIRA关闭', value: 'jira_closed' },
  { label: 'JIRA重开', value: 'jira_reopened' },
  { label: 'JIRA新增建议', value: 'jira_suggestion' },
  { label: 'JIRA新增问题', value: 'jira_issue' },
  { label: 'JIRA新增用例', value: 'jira_new_case' },
  { label: 'JIRA修改用例', value: 'jira_modified_case' },
  { label: 'JIRA转现场', value: 'jira_transferred' },
  { label: '验收编写用例', value: 'acc_case_written' },
  { label: '验收发现问题', value: 'acc_issue_found' },
  { label: '验收回归', value: 'acc_regression' },
  { label: '报告编写', value: 'report_write' },
  { label: '报告修订', value: 'report_revise' },
  { label: '记录数', value: 'record_count' },
]

const exportForm = reactive({
  format: 'excel',
  period: 'week',
  year: null,
  month: null,
  quarter: null,
  week_number: null,
  team: '',
  fields: fieldOptions.map(f => f.value),
})

const exporting = ref(false)
const previewLoading = ref(false)
const previewData = ref([])

function resetForm() {
  exportForm.format = 'excel'
  exportForm.period = 'week'
  exportForm.year = null
  exportForm.month = null
  exportForm.quarter = null
  exportForm.week_number = null
  exportForm.team = ''
  exportForm.fields = fieldOptions.map(f => f.value)
}

function buildParams() {
  const params = {
    format: exportForm.format,
    period: exportForm.period,
  }
  if (exportForm.year) params.year = parseInt(exportForm.year)
  if (exportForm.month) params.month = exportForm.month
  if (exportForm.quarter) params.quarter = exportForm.quarter
  if (exportForm.week_number) params.week_number = exportForm.week_number
  if (exportForm.team) params.team = exportForm.team
  if (exportForm.fields.length > 0) params.fields = exportForm.fields
  return params
}

async function handleExport() {
  exporting.value = true
  try {
    const params = buildParams()
    let blob
    const filename = exportForm.format === 'excel' ? 'workload_stats.xlsx' : 'workload_stats.pdf'
    if (exportForm.format === 'excel') {
      blob = await exportApi.excel(params)
    } else {
      blob = await exportApi.pdf(params)
    }
    saveAs(new Blob([blob]), filename)
    ElMessage.success('导出成功')
  } catch (e) {
    // 错误已由拦截器处理
  } finally {
    exporting.value = false
  }
}

async function loadPreview() {
  previewLoading.value = true
  try {
    const params = { period: exportForm.period }
    if (exportForm.year) params.year = parseInt(exportForm.year)
    if (exportForm.month) params.month = exportForm.month
    if (exportForm.quarter) params.quarter = exportForm.quarter
    if (exportForm.week_number) params.week_number = exportForm.week_number
    if (exportForm.team) params.team = exportForm.team
    previewData.value = await statisticsApi.category(params)
  } finally {
    previewLoading.value = false
  }
}
</script>

<style scoped>
.el-radio {
  align-items: center;
}

.el-radio :deep(.el-radio__label) {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
</style>
