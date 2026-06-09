<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">数据统计</span>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-radio-group v-model="period" @change="loadStats">
        <el-radio-button value="week">周统计</el-radio-button>
        <el-radio-button value="month">月统计</el-radio-button>
        <el-radio-button value="quarter">季度统计</el-radio-button>
        <el-radio-button value="year">年统计</el-radio-button>
      </el-radio-group>
      <el-date-picker v-model="filterYear" type="year" placeholder="年份" value-format="YYYY"
        style="width: 120px" @change="loadStats" />
      <el-select v-model="viewMode" style="width: 140px" @change="loadStats">
        <el-option label="个人统计" value="personal" />
        <el-option label="团队统计" value="team" />
        <el-option label="分类统计" value="category" />
      </el-select>
      <el-button type="primary" icon="Search" @click="loadStats">搜索</el-button>
      <el-button icon="Refresh" @click="loadStats">刷新</el-button>
    </div>

    <!-- 个人/分类统计表格 -->
    <div v-if="viewMode !== 'team'" class="card">
      <div class="card-title">{{ viewMode === 'personal' ? '个人' : '分类' }}统计明细</div>
      <el-table :data="statsData" v-loading="loading" stripe border style="width: 100%">
        <el-table-column prop="label" label="周期" min-width="140" fixed />
        <el-table-column label="JIRA处理" align="center">
          <el-table-column label="关闭" min-width="80" align="center">
            <template #default="{ row }">{{ row.jira.closed_count }}</template>
          </el-table-column>
          <el-table-column label="重开" min-width="80" align="center">
            <template #default="{ row }">{{ row.jira.reopened_count }}</template>
          </el-table-column>
          <el-table-column label="新增建议" min-width="90" align="center">
            <template #default="{ row }">{{ row.jira.new_suggestion_count }}</template>
          </el-table-column>
          <el-table-column label="新增问题" min-width="90" align="center">
            <template #default="{ row }">{{ row.jira.new_issue_count }}</template>
          </el-table-column>
          <el-table-column label="新增用例" min-width="90" align="center">
            <template #default="{ row }">{{ row.jira.new_case_count }}</template>
          </el-table-column>
          <el-table-column label="修改用例" min-width="90" align="center">
            <template #default="{ row }">{{ row.jira.modified_case_count }}</template>
          </el-table-column>
          <el-table-column label="转现场" min-width="80" align="center">
            <template #default="{ row }">{{ row.jira.transferred_count }}</template>
          </el-table-column>
        </el-table-column>
        <el-table-column label="验收" align="center">
          <el-table-column label="编写用例" min-width="90" align="center">
            <template #default="{ row }">{{ row.acceptance.case_written_count }}</template>
          </el-table-column>
          <el-table-column label="发现问题" min-width="90" align="center">
            <template #default="{ row }">{{ row.acceptance.issue_found_count }}</template>
          </el-table-column>
          <el-table-column label="回归" min-width="80" align="center">
            <template #default="{ row }">{{ row.acceptance.regression_count }}</template>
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
        <el-table-column prop="record_count" label="记录数" min-width="80" align="center" />
      </el-table>
    </div>

    <!-- 团队统计表格 -->
    <div v-else class="card">
      <div class="card-title">团队统计汇总</div>
      <el-table :data="teamData" v-loading="loading" stripe border style="width: 100%">
        <el-table-column prop="real_name" label="姓名" min-width="100" fixed />
        <el-table-column prop="team" label="团队" min-width="120" />
        <el-table-column label="JIRA处理" align="center">
          <el-table-column label="关闭" min-width="70" align="center">
            <template #default="{ row }">{{ row.jira.closed_count }}</template>
          </el-table-column>
          <el-table-column label="重开" min-width="70" align="center">
            <template #default="{ row }">{{ row.jira.reopened_count }}</template>
          </el-table-column>
          <el-table-column label="新增问题" min-width="90" align="center">
            <template #default="{ row }">{{ row.jira.new_issue_count }}</template>
          </el-table-column>
          <el-table-column label="转现场" min-width="80" align="center">
            <template #default="{ row }">{{ row.jira.transferred_count }}</template>
          </el-table-column>
        </el-table-column>
        <el-table-column label="验收" align="center">
          <el-table-column label="用例" min-width="70" align="center">
            <template #default="{ row }">{{ row.acceptance.case_written_count }}</template>
          </el-table-column>
          <el-table-column label="问题" min-width="70" align="center">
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
        <el-table-column prop="record_count" label="记录数" min-width="80" align="center" />
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { statisticsApi } from '@/api'

const period = ref('week')
const filterYear = ref(null)
const viewMode = ref('personal')
const loading = ref(false)
const statsData = ref([])
const teamData = ref([])

async function loadStats() {
  loading.value = true
  try {
    const params = { period: period.value }
    if (filterYear.value) params.year = parseInt(filterYear.value)

    if (viewMode.value === 'personal') {
      statsData.value = await statisticsApi.personal(params)
    } else if (viewMode.value === 'team') {
      teamData.value = await statisticsApi.team(params)
    } else {
      statsData.value = await statisticsApi.category(params)
    }
  } finally {
    loading.value = false
  }
}

loadStats()
</script>
