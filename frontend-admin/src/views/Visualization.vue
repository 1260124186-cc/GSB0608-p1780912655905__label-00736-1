<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">可视化展示</span>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-radio-group v-model="period" @change="loadData">
        <el-radio-button value="week">周</el-radio-button>
        <el-radio-button value="month">月</el-radio-button>
        <el-radio-button value="quarter">季度</el-radio-button>
        <el-radio-button value="year">年</el-radio-button>
      </el-radio-group>
      <el-date-picker v-model="filterYear" type="year" placeholder="年份" value-format="YYYY"
        style="width: 120px" @change="loadData" />
      <el-select v-model="chartCategory" placeholder="工作类型" style="width: 140px" @change="updateCharts">
        <el-option label="全部" value="all" />
        <el-option label="JIRA处理" value="jira" />
        <el-option label="参与验收" value="acceptance" />
        <el-option label="报告编写" value="report" />
      </el-select>
      <el-button type="primary" icon="Search" @click="loadData">搜索</el-button>
      <el-button icon="Refresh" @click="loadData">刷新</el-button>
    </div>

    <!-- 汇总卡片 -->
    <div class="stat-cards">
      <div class="stat-card stat-card--blue">
        <div class="stat-card__icon"><el-icon :size="28"><Finished /></el-icon></div>
        <div class="stat-card__content">
          <div class="stat-value">{{ summary.jiraClosed }}</div>
          <div class="stat-label">JIRA关闭总数</div>
        </div>
      </div>
      <div class="stat-card stat-card--orange">
        <div class="stat-card__icon"><el-icon :size="28"><WarningFilled /></el-icon></div>
        <div class="stat-card__content">
          <div class="stat-value">{{ summary.jiraIssue }}</div>
          <div class="stat-label">JIRA新增问题</div>
        </div>
      </div>
      <div class="stat-card stat-card--green">
        <div class="stat-card__icon"><el-icon :size="28"><DocumentChecked /></el-icon></div>
        <div class="stat-card__content">
          <div class="stat-value">{{ summary.accCase }}</div>
          <div class="stat-label">验收编写用例</div>
        </div>
      </div>
      <div class="stat-card stat-card--gray">
        <div class="stat-card__icon"><el-icon :size="28"><Document /></el-icon></div>
        <div class="stat-card__content">
          <div class="stat-value">{{ summary.reportTotal }}</div>
          <div class="stat-label">报告编写/修订</div>
        </div>
      </div>
      <div class="stat-card stat-card--purple">
        <div class="stat-card__icon"><el-icon :size="28"><DataLine /></el-icon></div>
        <div class="stat-card__content">
          <div class="stat-value">{{ summary.recordCount }}</div>
          <div class="stat-label">记录总数</div>
        </div>
      </div>
    </div>

    <!-- 图表区域 -->
    <el-row :gutter="24">
      <el-col :xs="24" :sm="24" :md="12" :lg="12">
        <div class="card">
          <div class="card-title">柱状图 - 工作量趋势</div>
          <template v-if="statsData.length > 0">
            <v-chart :option="barOption" style="height: 420px" autoresize />
          </template>
          <el-empty v-else description="暂无数据，请调整筛选条件" :image-size="120" />
        </div>
      </el-col>
      <el-col :xs="24" :sm="24" :md="12" :lg="12">
        <div class="card">
          <div class="card-title">折线图 - 工作量变化</div>
          <template v-if="statsData.length > 0">
            <v-chart :option="lineOption" style="height: 420px" autoresize />
          </template>
          <el-empty v-else description="暂无数据，请调整筛选条件" :image-size="120" />
        </div>
      </el-col>
    </el-row>

    <!-- 明细表格 -->
    <div class="card">
      <div class="card-title">数据明细表</div>
      <el-table :data="statsData" v-loading="loading" stripe border style="width: 100%">
        <el-table-column prop="label" label="周期" min-width="140" fixed />
        <el-table-column label="JIRA处理" align="center">
          <el-table-column label="关闭" min-width="80" align="center">
            <template #default="{ row }">{{ row.jira.closed_count }}</template>
          </el-table-column>
          <el-table-column label="重开" min-width="80" align="center">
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
import { ref, computed } from 'vue'
import { statisticsApi } from '@/api'

const period = ref('week')
const filterYear = ref(null)
const chartCategory = ref('all')
const loading = ref(false)
const statsData = ref([])

const summary = computed(() => {
  let jiraClosed = 0, jiraIssue = 0, accCase = 0, reportTotal = 0, recordCount = 0
  for (const s of statsData.value) {
    jiraClosed += s.jira.closed_count
    jiraIssue += s.jira.new_issue_count
    accCase += s.acceptance.case_written_count
    reportTotal += s.report.write_count + s.report.revise_count
    recordCount += s.record_count
  }
  return { jiraClosed, jiraIssue, accCase, reportTotal, recordCount }
})

function getSeriesByCategory() {
  const labels = statsData.value.map(s => s.label).reverse()
  const data = [...statsData.value].reverse()

  if (chartCategory.value === 'jira' || chartCategory.value === 'all') {
    var jiraSeries = [
      { name: 'JIRA关闭', data: data.map(s => s.jira.closed_count) },
      { name: 'JIRA重开', data: data.map(s => s.jira.reopened_count) },
      { name: 'JIRA新增问题', data: data.map(s => s.jira.new_issue_count) },
    ]
  }
  if (chartCategory.value === 'acceptance' || chartCategory.value === 'all') {
    var accSeries = [
      { name: '验收用例', data: data.map(s => s.acceptance.case_written_count) },
      { name: '验收问题', data: data.map(s => s.acceptance.issue_found_count) },
    ]
  }
  if (chartCategory.value === 'report' || chartCategory.value === 'all') {
    var rptSeries = [
      { name: '报告编写', data: data.map(s => s.report.write_count) },
      { name: '报告修订', data: data.map(s => s.report.revise_count) },
    ]
  }

  let series = []
  if (jiraSeries) series.push(...jiraSeries)
  if (accSeries) series.push(...accSeries)
  if (rptSeries) series.push(...rptSeries)

  return { labels, series }
}

// 0值用极小值占位，tooltip显示0
const MIN_VAL = 0.08

const barOption = computed(() => {
  const { labels, series } = getSeriesByCategory()
  
  return {
    tooltip: { 
      trigger: 'axis',
      valueFormatter: (val) => val <= MIN_VAL ? 0 : val
    },
    legend: { bottom: 0, textStyle: { fontSize: 12 } },
    grid: { top: 30, bottom: 80, left: 3, right: 3, containLabel: true },
    xAxis: { 
      type: 'category', 
      data: labels, 
      axisLabel: { rotate: 30, fontSize: 11, interval: 0 },
      axisTick: { alignWithLabel: true },
      boundaryGap: true
    },
    yAxis: { type: 'value', minInterval: 1 },
    series: series.map(s => ({ 
      name: s.name, 
      type: 'bar', 
      data: s.data.map(v => v === 0 ? MIN_VAL : v), 
      barMaxWidth: 16,
      barGap: '15%',
      barCategoryGap: '40%'
    })),
  }
})

const lineOption = computed(() => {
  const { labels, series } = getSeriesByCategory()
  
  return {
    tooltip: { trigger: 'axis' },
    legend: { bottom: 0, textStyle: { fontSize: 12 } },
    grid: { top: 30, bottom: 80, left: 3, right: 3, containLabel: true },
    xAxis: { 
      type: 'category', 
      data: labels, 
      axisLabel: { rotate: 30, fontSize: 11, interval: 0 },
      axisTick: { alignWithLabel: true },
      boundaryGap: true
    },
    yAxis: { type: 'value', minInterval: 1 },
    series: series.map(s => ({ name: s.name, type: 'line', data: s.data, smooth: true })),
  }
})

function updateCharts() {
  // computed 会自动响应
}

async function loadData() {
  loading.value = true
  try {
    const params = { period: period.value }
    if (filterYear.value) params.year = parseInt(filterYear.value)
    statsData.value = await statisticsApi.category(params)
  } finally {
    loading.value = false
  }
}

loadData()
</script>

<style lang="scss" scoped>
.stat-cards {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: #fff;
  border-radius: 10px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  border: 1px solid #ebeef5;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  transition: transform 0.25s ease, box-shadow 0.25s ease;

  &:hover {
    transform: translateY(-3px);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);
  }

  .stat-card__icon {
    width: 52px;
    height: 52px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .stat-card__content {
    flex: 1;
    min-width: 0;
  }

  .stat-value {
    font-size: 26px;
    font-weight: 700;
    line-height: 1.2;
  }

  .stat-label {
    font-size: 13px;
    color: #909399;
    margin-top: 4px;
  }

  &--blue {
    .stat-card__icon { background: rgba(64, 158, 255, 0.1); color: #409eff; }
    .stat-value { color: #409eff; }
  }
  &--orange {
    .stat-card__icon { background: rgba(230, 162, 60, 0.1); color: #e6a23c; }
    .stat-value { color: #e6a23c; }
  }
  &--green {
    .stat-card__icon { background: rgba(103, 194, 58, 0.1); color: #67c23a; }
    .stat-value { color: #67c23a; }
  }
  &--gray {
    .stat-card__icon { background: rgba(144, 147, 153, 0.1); color: #909399; }
    .stat-value { color: #606266; }
  }
  &--purple {
    .stat-card__icon { background: rgba(139, 92, 246, 0.1); color: #8b5cf6; }
    .stat-value { color: #8b5cf6; }
  }
}

@media (max-width: 1200px) {
  .stat-cards {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .stat-cards {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
