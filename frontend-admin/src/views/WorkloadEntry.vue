<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">工作量录入</span>
      <el-button type="primary" icon="Plus" @click="openDialog()">新增周报</el-button>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-date-picker v-model="filterYear" type="year" placeholder="选择年份" value-format="YYYY"
        style="width: 120px" @change="loadList" />
      <el-input-number v-model="filterWeek" :min="1" :max="53" :precision="0" placeholder="周次"
        controls-position="right" style="width: 120px" @change="loadList" />
      <el-select v-model="filterStatus" placeholder="状态" clearable style="width: 120px" @change="loadList">
        <el-option label="草稿" value="draft" />
        <el-option label="已提交" value="submitted" />
      </el-select>
      <el-button type="primary" icon="Search" @click="loadList">搜索</el-button>
      <el-button icon="Refresh" @click="resetFilter">重置</el-button>
    </div>

    <!-- 数据表格 -->
    <div class="card">
      <el-table :data="tableData" v-loading="tableLoading" stripe border style="width: 100%">
        <el-table-column prop="week_start_date" label="周起始日" min-width="120" />
        <el-table-column prop="year" label="年份" width="80" align="center" />
        <el-table-column prop="week_number" label="周次" width="80" align="center" />
        <el-table-column label="JIRA处理" align="center">
          <el-table-column label="关闭" min-width="70" align="center">
            <template #default="{ row }">{{ row.jira?.closed_count || 0 }}</template>
          </el-table-column>
          <el-table-column label="重开" min-width="70" align="center">
            <template #default="{ row }">{{ row.jira?.reopened_count || 0 }}</template>
          </el-table-column>
          <el-table-column label="新增问题" min-width="90" align="center">
            <template #default="{ row }">{{ row.jira?.new_issue_count || 0 }}</template>
          </el-table-column>
          <el-table-column label="转现场" min-width="80" align="center">
            <template #default="{ row }">{{ row.jira?.transferred_count || 0 }}</template>
          </el-table-column>
        </el-table-column>
        <el-table-column label="验收" align="center">
          <el-table-column label="用例" min-width="70" align="center">
            <template #default="{ row }">{{ row.acceptance?.case_written_count || 0 }}</template>
          </el-table-column>
          <el-table-column label="问题" min-width="70" align="center">
            <template #default="{ row }">{{ row.acceptance?.issue_found_count || 0 }}</template>
          </el-table-column>
        </el-table-column>
        <el-table-column label="报告" min-width="80" align="center">
          <template #default="{ row }">{{ row.reports?.length || 0 }}篇</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" min-width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 'submitted' ? 'success' : 'info'" size="small">
              {{ row.status === 'submitted' ? '已提交' : '草稿' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" align="center" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" icon="View" @click="openDialog(row, true)">查看</el-button>
            <el-button link type="primary" icon="Edit" @click="openDialog(row)">编辑</el-button>
            <el-popconfirm title="确定删除该记录？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button link type="danger" icon="Delete">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <div style="display: flex; justify-content: flex-end; margin-top: 16px">
        <el-pagination v-model:current-page="page" v-model:page-size="pageSize"
          :total="total" :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next"
          @size-change="loadList" @current-change="loadList" />
      </div>
    </div>

    <!-- 新增/编辑弹窗 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="800px"
      :close-on-click-modal="false" top="5vh"
      @closed="onDialogClosed">
      <div class="dialog-scroll-body">
        <el-form ref="formRef" :model="form" :rules="formRules" label-width="110px" :disabled="isView">
          <div class="card" style="margin-bottom: 16px">
            <div class="card-title">基本信息</div>
            <el-form-item label="周起始日期" prop="week_start_date">
              <el-date-picker v-model="form.week_start_date" type="date" placeholder="请选择周一日期"
                value-format="YYYY-MM-DD" :disabled-date="disableNonMonday" style="width: 200px" />
            </el-form-item>
          </div>

          <div class="card" style="margin-bottom: 16px">
            <div class="card-title">JIRA处理情况</div>
            <el-row :gutter="16">
              <el-col :span="8">
                <el-form-item label="关闭数"><el-input-number v-model="form.jira.closed_count" :min="0" :precision="0" controls-position="right" style="width: 100%" /></el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="重开数"><el-input-number v-model="form.jira.reopened_count" :min="0" :precision="0" controls-position="right" style="width: 100%" /></el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="新增建议数"><el-input-number v-model="form.jira.new_suggestion_count" :min="0" :precision="0" controls-position="right" style="width: 100%" /></el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="新增问题数"><el-input-number v-model="form.jira.new_issue_count" :min="0" :precision="0" controls-position="right" style="width: 100%" /></el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="新增用例数"><el-input-number v-model="form.jira.new_case_count" :min="0" :precision="0" controls-position="right" style="width: 100%" /></el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="修改用例数"><el-input-number v-model="form.jira.modified_case_count" :min="0" :precision="0" controls-position="right" style="width: 100%" /></el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="转现场数"><el-input-number v-model="form.jira.transferred_count" :min="0" :precision="0" controls-position="right" style="width: 100%" /></el-form-item>
              </el-col>
              <el-col :span="16">
                <el-form-item label="转现场原因"><el-input v-model="form.jira.transfer_reason" type="textarea" :rows="2" placeholder="请输入转现场原因" /></el-form-item>
              </el-col>
            </el-row>
          </div>

          <div class="card" style="margin-bottom: 16px">
            <div class="card-title">参与验收情况</div>
            <el-row :gutter="16">
              <el-col :span="8">
                <el-form-item label="编写用例数"><el-input-number v-model="form.acceptance.case_written_count" :min="0" :precision="0" controls-position="right" style="width: 100%" /></el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="发现问题数"><el-input-number v-model="form.acceptance.issue_found_count" :min="0" :precision="0" controls-position="right" style="width: 100%" /></el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="回归问题数"><el-input-number v-model="form.acceptance.regression_count" :min="0" :precision="0" controls-position="right" style="width: 100%" /></el-form-item>
              </el-col>
            </el-row>
          </div>

          <div class="card">
            <div class="card-title" style="display: flex; justify-content: space-between; align-items: center">
              <span>报告编写情况</span>
              <el-button v-if="!isView" type="primary" link icon="Plus" @click="addReport">添加报告</el-button>
            </div>
            <div v-for="(rpt, idx) in form.reports" :key="idx" style="margin-bottom: 12px; padding: 12px; background: #f5f7fa; border-radius: 6px">
              <el-row :gutter="16" align="middle">
                <el-col :span="8">
                  <el-form-item label="类型" style="margin-bottom: 0">
                    <el-select v-model="rpt.report_type" placeholder="选择类型" style="width: 100%; min-width: 140px">
                      <el-option label="编写测试报告" value="write" />
                      <el-option label="参与修订报告" value="revise" />
                    </el-select>
                  </el-form-item>
                </el-col>
                <el-col :span="7">
                  <el-form-item label="版本" style="margin-bottom: 0">
                    <el-input v-model="rpt.version_name" placeholder="如: V2.1.0" style="min-width: 120px" />
                  </el-form-item>
                </el-col>
                <el-col :span="7">
                  <el-form-item label="备注" style="margin-bottom: 0">
                    <el-input v-model="rpt.description" placeholder="可选" />
                  </el-form-item>
                </el-col>
                <el-col :span="2" style="text-align: center">
                  <el-button v-if="!isView" type="danger" icon="Delete" circle @click="form.reports.splice(idx, 1)" />
                </el-col>
              </el-row>
            </div>
            <el-empty v-if="form.reports.length === 0" description="暂无报告条目" :image-size="60" />
          </div>
        </el-form>
      </div>
      <template #footer>
        <el-button @click="dialogVisible = false">{{ isView ? '关闭' : '取消' }}</el-button>
        <template v-if="!isView">
          <el-button type="info" :loading="submitLoading" @click="handleSubmit('draft')">保存草稿</el-button>
          <el-button type="primary" :loading="submitLoading" @click="handleSubmit('submitted')">提交</el-button>
        </template>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { workloadApi } from '@/api'

// 列表
const tableData = ref([])
const tableLoading = ref(false)
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const filterYear = ref(null)
const filterWeek = ref(null)
const filterStatus = ref('')

async function loadList() {
  tableLoading.value = true
  try {
    const params = { page: page.value, size: pageSize.value }
    if (filterYear.value) params.year = parseInt(filterYear.value)
    if (filterWeek.value) params.week_number = filterWeek.value
    if (filterStatus.value) params.status = filterStatus.value
    const res = await workloadApi.getList(params)
    tableData.value = res.items
    total.value = res.total
  } finally {
    tableLoading.value = false
  }
}

function resetFilter() {
  filterYear.value = null
  filterWeek.value = null
  filterStatus.value = ''
  page.value = 1
  loadList()
}

// 弹窗
const dialogVisible = ref(false)
const isView = ref(false)
const editId = ref(null)
const formRef = ref(null)
const submitLoading = ref(false)

const dialogTitle = computed(() => {
  if (isView.value) return '查看工作量详情'
  return editId.value ? '编辑工作量' : '新增周工作量'
})

function getEmptyForm() {
  return {
    week_start_date: '',
    jira: {
      closed_count: 0, reopened_count: 0, new_suggestion_count: 0,
      new_issue_count: 0, new_case_count: 0, modified_case_count: 0,
      transferred_count: 0, transfer_reason: '',
    },
    acceptance: { case_written_count: 0, issue_found_count: 0, regression_count: 0 },
    reports: [],
  }
}

const form = reactive(getEmptyForm())
const formRules = {
  week_start_date: [{ required: true, message: '请选择周起始日期', trigger: 'change' }],
}

function disableNonMonday(date) {
  return date.getDay() !== 1
}

function openDialog(row = null, viewOnly = false) {
  isView.value = viewOnly
  editId.value = row?.id || null
  Object.assign(form, getEmptyForm())
  if (row) {
    form.week_start_date = row.week_start_date
    if (row.jira) Object.assign(form.jira, row.jira)
    if (row.acceptance) Object.assign(form.acceptance, row.acceptance)
    form.reports = row.reports ? row.reports.map(r => ({ ...r })) : []
  }
  dialogVisible.value = true
}

function onDialogClosed() {
  formRef.value?.resetFields()
  formRef.value?.clearValidate()
  Object.assign(form, getEmptyForm())
}

function addReport() {
  form.reports.push({ report_type: 'write', version_name: '', description: '' })
}

async function handleSubmit(status) {
  if (!isView.value) {
    const valid = await formRef.value?.validate().catch(() => false)
    if (!valid) return
  }
  submitLoading.value = true
  try {
    // 构建提交数据，确保所有数字字段为整数
    const payload = {
      week_start_date: form.week_start_date,
      jira: {
        closed_count: parseInt(form.jira.closed_count) || 0,
        reopened_count: parseInt(form.jira.reopened_count) || 0,
        new_suggestion_count: parseInt(form.jira.new_suggestion_count) || 0,
        new_issue_count: parseInt(form.jira.new_issue_count) || 0,
        new_case_count: parseInt(form.jira.new_case_count) || 0,
        modified_case_count: parseInt(form.jira.modified_case_count) || 0,
        transferred_count: parseInt(form.jira.transferred_count) || 0,
        transfer_reason: form.jira.transfer_reason || '',
      },
      acceptance: {
        case_written_count: parseInt(form.acceptance.case_written_count) || 0,
        issue_found_count: parseInt(form.acceptance.issue_found_count) || 0,
        regression_count: parseInt(form.acceptance.regression_count) || 0,
      },
      reports: form.reports.filter(r => r.version_name).map(r => ({
        report_type: r.report_type,
        version_name: r.version_name,
        description: r.description || '',
      })),
    }

    if (editId.value) {
      payload.status = status
      await workloadApi.update(editId.value, payload)
      ElMessage.success('更新成功')
    } else {
      await workloadApi.create(payload)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadList()
  } finally {
    submitLoading.value = false
  }
}

async function handleDelete(id) {
  await workloadApi.delete(id)
  ElMessage.success('删除成功')
  loadList()
}

// 初始化
loadList()
</script>

<style lang="scss" scoped>
.dialog-scroll-body {
  max-height: 60vh;
  overflow-y: auto;
  padding: 0 4px;
}
</style>
