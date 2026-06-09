<template>
  <div class="dashboard-container">
    <div class="page-header">
      <span class="page-title">工作台</span>
      <span class="page-subtitle">{{ greetingText }}，{{ userStore.realName }}</span>
      <div class="header-actions">
        <el-button :icon="Setting" circle size="small" @click="configVisible = true" title="卡片配置" />
        <el-button v-if="!loading" :icon="Refresh" circle size="small" @click="loadDashboard" />
      </div>
    </div>

    <div v-loading="loading" class="dashboard-content">
      <el-row v-if="isVisible('weekly_status')" :gutter="16">
        <el-col :xs="24" :sm="12" :md="8" :lg="6" class="stat-col">
          <el-card shadow="hover" class="status-card" :class="statusCardClass">
            <div class="status-card__header">
              <el-icon :size="24"><component :is="statusIcon" /></el-icon>
              <span class="status-label">本周周报状态</span>
            </div>
            <div class="status-value">{{ dashboardData.weekly_status?.status_label || '未填写' }}</div>
            <div class="status-desc">{{ weekRangeText }}</div>
            <el-button v-if="dashboardData.weekly_status?.status !== 'submitted' && dashboardData.weekly_status?.status !== 'approved'"
              type="primary" size="small" class="status-action" @click="goToWorkload">
              去填写
            </el-button>
          </el-card>
        </el-col>

        <el-col v-if="isVisible('jira_closed')" :xs="24" :sm="12" :md="8" :lg="6" class="stat-col">
          <el-card shadow="hover" class="metric-card">
            <div class="metric-card__icon metric-card__icon--blue">
              <el-icon :size="28"><Finished /></el-icon>
            </div>
            <div class="metric-card__content">
              <div class="metric-value">{{ dashboardData.yearly_metrics?.jira_closed || 0 }}</div>
              <div class="metric-label">本年累计关闭 JIRA</div>
            </div>
          </el-card>
        </el-col>

        <el-col v-if="isVisible('acceptance_cases')" :xs="24" :sm="12" :md="8" :lg="6" class="stat-col">
          <el-card shadow="hover" class="metric-card">
            <div class="metric-card__icon metric-card__icon--green">
              <el-icon :size="28"><DocumentChecked /></el-icon>
            </div>
            <div class="metric-card__content">
              <div class="metric-value">{{ dashboardData.yearly_metrics?.acceptance_cases || 0 }}</div>
              <div class="metric-label">本年累计编写用例</div>
            </div>
          </el-card>
        </el-col>

        <el-col v-if="isVisible('reports_written')" :xs="24" :sm="12" :md="8" :lg="6" class="stat-col">
          <el-card shadow="hover" class="metric-card">
            <div class="metric-card__icon metric-card__icon--orange">
              <el-icon :size="28"><Document /></el-icon>
            </div>
            <div class="metric-card__content">
              <div class="metric-value">{{ dashboardData.yearly_metrics?.reports_written || 0 }}</div>
              <div class="metric-label">本年累计编写报告</div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-row v-if="isVisible('jira_trend') || isVisible('recent_activities')" :gutter="16" class="chart-row">
        <el-col v-if="isVisible('jira_trend')" :xs="24" :sm="24" :md="isVisible('recent_activities') ? 12 : 24" :lg="isVisible('recent_activities') ? 12 : 24">
          <el-card shadow="hover" class="chart-card">
            <template #header>
              <div class="card-header">
                <span class="card-title">近 8 周 JIRA 关闭趋势</span>
              </div>
            </template>
            <v-chart :option="jiraTrendOption" style="height: 200px" autoresize />
          </el-card>
        </el-col>

        <el-col v-if="isVisible('recent_activities')" :xs="24" :sm="24" :md="isVisible('jira_trend') ? 12 : 24" :lg="isVisible('jira_trend') ? 12 : 24">
          <el-card shadow="hover" class="activity-card">
            <template #header>
              <div class="card-header">
                <span class="card-title">最近操作动态</span>
              </div>
            </template>
            <el-timeline class="activity-timeline">
              <el-timeline-item
                v-for="log in dashboardData.recent_activities"
                :key="log.id"
                :timestamp="formatTime(log.created_at)"
                placement="top"
                :type="getTimelineType(log.action)"
              >
                <div class="activity-item">
                  <span class="activity-action">{{ log.action_label }}</span>
                  <span class="activity-resource">{{ log.resource }}</span>
                  <span v-if="log.detail" class="activity-detail">{{ log.detail }}</span>
                </div>
              </el-timeline-item>
              <el-empty v-if="!dashboardData.recent_activities?.length" description="暂无操作记录" :image-size="60" />
            </el-timeline>
          </el-card>
        </el-col>
      </el-row>

      <template v-if="userStore.isAdmin">
        <el-row v-if="isVisible('team_rate') || isVisible('pending_approvals') || isVisible('overdue_count')" :gutter="16" class="chart-row">
          <el-col v-if="isVisible('team_rate')" :xs="24" :sm="12" :md="8" :lg="6" class="stat-col">
            <el-card shadow="hover" class="metric-card metric-card--purple">
              <div class="metric-card__icon metric-card__icon--purple">
                <el-icon :size="28"><CircleCheck /></el-icon>
              </div>
              <div class="metric-card__content">
                <div class="metric-value">{{ adminData.team_submission_rate?.rate || 0 }}%</div>
                <div class="metric-label">全团队本周提交率</div>
                <div class="metric-sub">
                  {{ adminData.team_submission_rate?.submitted_count || 0 }} / {{ adminData.team_submission_rate?.total_count || 0 }} 人
                </div>
              </div>
            </el-card>
          </el-col>

          <el-col v-if="isVisible('pending_approvals')" :xs="24" :sm="12" :md="8" :lg="6" class="stat-col">
            <el-card shadow="hover" class="metric-card metric-card--red">
              <div class="metric-card__icon metric-card__icon--red">
                <el-icon :size="28"><Bell /></el-icon>
              </div>
              <div class="metric-card__content">
                <div class="metric-value">{{ adminData.pending_approvals?.count || 0 }}</div>
                <div class="metric-label">待审批周报数量</div>
              </div>
            </el-card>
          </el-col>

          <el-col v-if="isVisible('overdue_count')" :xs="24" :sm="12" :md="8" :lg="6" class="stat-col">
            <el-card shadow="hover" class="metric-card metric-card--warning">
              <div class="metric-card__icon metric-card__icon--warning">
                <el-icon :size="28"><WarningFilled /></el-icon>
              </div>
              <div class="metric-card__content">
                <div class="metric-value">{{ adminData.overdue_users?.length || 0 }}</div>
                <div class="metric-label">逾期未提交人数</div>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-row v-if="isVisible('team_progress') || isVisible('workload_trend')" :gutter="16" class="chart-row">
          <el-col v-if="isVisible('team_progress')" :xs="24" :sm="24" :md="isVisible('workload_trend') ? 12 : 24" :lg="isVisible('workload_trend') ? 12 : 24">
            <el-card shadow="hover" class="chart-card">
              <template #header>
                <div class="card-header">
                  <span class="card-title">各团队提交进度</span>
                </div>
              </template>
              <v-chart :option="teamProgressOption" style="height: 280px" autoresize />
            </el-card>
          </el-col>

          <el-col v-if="isVisible('workload_trend')" :xs="24" :sm="24" :md="isVisible('team_progress') ? 12 : 24" :lg="isVisible('team_progress') ? 12 : 24">
            <el-card shadow="hover" class="chart-card">
              <template #header>
                <div class="card-header">
                  <span class="card-title">近 30 天团队工作量趋势</span>
                </div>
              </template>
              <v-chart :option="workloadTrendOption" style="height: 280px" autoresize />
            </el-card>
          </el-col>
        </el-row>

        <el-row v-if="isVisible('overdue_list')" :gutter="16" class="chart-row">
          <el-col :span="24">
            <el-card shadow="hover" class="overdue-card">
              <template #header>
                <div class="card-header">
                  <span class="card-title card-title--warning">
                    <el-icon><WarningFilled /></el-icon> 逾期未提交人员名单
                  </span>
                </div>
              </template>
              <el-table :data="adminData.overdue_users" stripe size="small" max-height="300">
                <el-table-column type="index" label="#" width="60" />
                <el-table-column prop="real_name" label="姓名" />
                <el-table-column prop="team" label="所属团队" />
                <el-table-column label="操作" width="120">
                  <template #default>
                    <el-button type="primary" link size="small">提醒</el-button>
                  </template>
                </el-table-column>
                <template #empty>
                  <el-empty description="所有成员均已提交，太棒了！" :image-size="80" />
                </template>
              </el-table>
            </el-card>
          </el-col>
        </el-row>
      </template>
    </div>

    <el-dialog v-model="configVisible" title="卡片配置" width="480px" :close-on-click-modal="false">
      <div class="config-section">
        <div class="config-section__title">个人视角</div>
        <el-checkbox-group v-model="localConfig">
          <div class="config-item" v-for="card in personalCards" :key="card.key">
            <el-checkbox :value="card.key" :label="card.key">{{ card.label }}</el-checkbox>
          </div>
        </el-checkbox-group>
      </div>
      <div v-if="userStore.isAdmin" class="config-section">
        <div class="config-section__title">管理员视角</div>
        <el-checkbox-group v-model="localConfig">
          <div class="config-item" v-for="card in adminCards" :key="card.key">
            <el-checkbox :value="card.key" :label="card.key">{{ card.label }}</el-checkbox>
          </div>
        </el-checkbox-group>
      </div>
      <template #footer>
        <el-button @click="resetConfig">重置默认</el-button>
        <el-button @click="configVisible = false">取消</el-button>
        <el-button type="primary" @click="saveConfig">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import dayjs from 'dayjs'
import { useUserStore } from '@/stores/user'
import { dashboardApi } from '@/api'
import {
  Refresh, Setting, Finished, DocumentChecked, Document, CircleCheck, Bell,
  WarningFilled, TrendCharts, EditPen, Check, Clock, Close
} from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()
const loading = ref(false)
const dashboardData = ref({})
const adminData = ref({})
const configVisible = ref(false)

const personalCards = [
  { key: 'weekly_status', label: '本周周报状态' },
  { key: 'jira_closed', label: '本年累计关闭 JIRA' },
  { key: 'acceptance_cases', label: '本年累计编写用例' },
  { key: 'reports_written', label: '本年累计编写报告' },
  { key: 'jira_trend', label: '近 8 周 JIRA 关闭趋势图' },
  { key: 'recent_activities', label: '最近操作动态' },
]

const adminCards = [
  { key: 'team_rate', label: '全团队本周提交率' },
  { key: 'pending_approvals', label: '待审批周报数量' },
  { key: 'overdue_count', label: '逾期未提交人数' },
  { key: 'team_progress', label: '各团队提交进度条形图' },
  { key: 'workload_trend', label: '近 30 天工作量趋势图' },
  { key: 'overdue_list', label: '逾期未提交人员名单' },
]

const defaultConfig = [
  'weekly_status', 'jira_closed', 'acceptance_cases', 'reports_written',
  'jira_trend', 'recent_activities',
  'team_rate', 'pending_approvals', 'overdue_count',
  'team_progress', 'workload_trend', 'overdue_list',
]

const configStorageKey = computed(() => `dashboard_cards_${userStore.userInfo?.id || 'guest'}`)

function loadCardConfig() {
  try {
    const saved = localStorage.getItem(configStorageKey.value)
    if (saved) {
      const parsed = JSON.parse(saved)
      if (Array.isArray(parsed) && parsed.length > 0) return parsed
    }
  } catch (_) {}
  return [...defaultConfig]
}

const cardConfig = ref(loadCardConfig())
const localConfig = ref([...cardConfig.value])

function isVisible(key) {
  return cardConfig.value.includes(key)
}

function saveConfig() {
  cardConfig.value = [...localConfig.value]
  localStorage.setItem(configStorageKey.value, JSON.stringify(cardConfig.value))
  configVisible.value = false
}

function resetConfig() {
  localConfig.value = [...defaultConfig]
}

const greetingText = computed(() => {
  const hour = dayjs().hour()
  if (hour < 6) return '夜深了'
  if (hour < 9) return '早上好'
  if (hour < 12) return '上午好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

const weekRangeText = computed(() => {
  const start = dashboardData.value.weekly_status?.week_start_date
  if (!start) return ''
  const startDate = dayjs(start)
  const endDate = startDate.add(6, 'day')
  return `${startDate.format('MM-DD')} ~ ${endDate.format('MM-DD')}`
})

const statusIcon = computed(() => {
  const status = dashboardData.value.weekly_status?.status
  switch (status) {
    case 'draft': return EditPen
    case 'submitted': return Clock
    case 'approved': return Check
    default: return Close
  }
})

const statusCardClass = computed(() => {
  const status = dashboardData.value.weekly_status?.status
  return `status-card--${status || 'not_filled'}`
})

const jiraTrendOption = computed(() => {
  const trend = dashboardData.value.jira_trend || []
  const weeks = trend.map(t => t.week)
  const counts = trend.map(t => t.closed_count)
  return {
    tooltip: {
      trigger: 'axis',
      formatter: '{b}<br/>关闭数: {c}'
    },
    grid: { top: 20, right: 20, bottom: 30, left: 40 },
    xAxis: {
      type: 'category',
      data: weeks,
      axisLine: { lineStyle: { color: '#e4e7ed' } },
      axisLabel: { color: '#909399', fontSize: 11 }
    },
    yAxis: {
      type: 'value',
      minInterval: 1,
      axisLine: { show: false },
      splitLine: { lineStyle: { color: '#f0f2f5' } },
      axisLabel: { color: '#909399', fontSize: 11 }
    },
    series: [{
      data: counts,
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 6,
      lineStyle: { color: '#409eff', width: 2 },
      itemStyle: { color: '#409eff' },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(64,158,255,0.25)' },
            { offset: 1, color: 'rgba(64,158,255,0.02)' }
          ]
        }
      }
    }]
  }
})

const teamProgressOption = computed(() => {
  const progress = adminData.value.team_progress || []
  const teams = progress.map(t => t.team_name)
  const rates = progress.map(t => t.rate)
  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: (params) => {
        const idx = params[0].dataIndex
        const item = progress[idx]
        return `${item.team_name}<br/>提交率: ${item.rate}%<br/>${item.submitted_count}/${item.total_count} 人`
      }
    },
    grid: { top: 10, right: 50, bottom: 10, left: 90 },
    xAxis: {
      type: 'value',
      max: 100,
      axisLine: { show: false },
      splitLine: { lineStyle: { color: '#f0f2f5' } },
      axisLabel: { formatter: '{value}%', color: '#909399', fontSize: 11 }
    },
    yAxis: {
      type: 'category',
      data: teams,
      axisLine: { lineStyle: { color: '#e4e7ed' } },
      axisTick: { show: false },
      axisLabel: { color: '#606266', fontSize: 12 }
    },
    series: [{
      type: 'bar',
      data: rates,
      barWidth: 18,
      itemStyle: {
        borderRadius: [0, 4, 4, 0],
        color: (params) => {
          const v = params.value
          if (v >= 80) return '#67c23a'
          if (v >= 50) return '#e6a23c'
          return '#f56c6c'
        }
      },
      label: {
        show: true,
        position: 'right',
        formatter: '{c}%',
        fontSize: 11,
        color: '#606266'
      }
    }]
  }
})

const workloadTrendOption = computed(() => {
  const trend = adminData.value.team_workload_trend || []
  const dates = trend.map(t => t.date)
  const workloads = trend.map(t => t.total_workload)
  return {
    tooltip: { trigger: 'axis' },
    grid: { top: 20, right: 20, bottom: 30, left: 40 },
    xAxis: {
      type: 'category',
      data: dates,
      axisLine: { lineStyle: { color: '#e4e7ed' } },
      axisLabel: { color: '#909399', fontSize: 11 }
    },
    yAxis: {
      type: 'value',
      minInterval: 1,
      axisLine: { show: false },
      splitLine: { lineStyle: { color: '#f0f2f5' } },
      axisLabel: { color: '#909399', fontSize: 11 }
    },
    series: [{
      data: workloads,
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 6,
      lineStyle: { color: '#67c23a', width: 2 },
      itemStyle: { color: '#67c23a' },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(103,194,58,0.25)' },
            { offset: 1, color: 'rgba(103,194,58,0.02)' }
          ]
        }
      }
    }]
  }
})

function formatTime(time) {
  if (!time) return ''
  return dayjs(time).format('MM-DD HH:mm')
}

function getTimelineType(action) {
  const map = {
    LOGIN: 'primary',
    CREATE: 'success',
    UPDATE: 'warning',
    DELETE: 'danger',
    SUBMIT: 'success',
    APPROVE: 'success',
    REJECT: 'danger'
  }
  return map[action] || 'info'
}

function goToWorkload() {
  router.push('/workload')
}

async function loadDashboard() {
  loading.value = true
  try {
    dashboardData.value = await dashboardApi.personal()
    if (userStore.isAdmin) {
      adminData.value = await dashboardApi.admin()
    }
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadDashboard()
})
</script>

<style lang="scss" scoped>
.dashboard-container {
  padding: 20px;
  min-height: 100%;
}

.page-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;

  .page-title {
    font-size: 22px;
    font-weight: 600;
    color: #303133;
  }

  .page-subtitle {
    font-size: 14px;
    color: #909399;
  }

  .header-actions {
    margin-left: auto;
    display: flex;
    gap: 8px;
  }
}

.stat-col {
  margin-bottom: 16px;
}

.chart-row {
  margin-top: 0;
}

.status-card {
  height: 100%;
  border-radius: 10px;
  transition: all 0.3s ease;

  .status-card__header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 12px;

    .status-label {
      font-size: 14px;
      color: #909399;
    }
  }

  .status-value {
    font-size: 28px;
    font-weight: 700;
    margin-bottom: 4px;
  }

  .status-desc {
    font-size: 12px;
    color: #c0c4cc;
    margin-bottom: 12px;
  }

  .status-action {
    width: 100%;
  }

  &--not_filled {
    border-left: 4px solid #f56c6c;
    .status-value { color: #f56c6c; }
    .status-card__header { color: #f56c6c; }
  }

  &--draft {
    border-left: 4px solid #e6a23c;
    .status-value { color: #e6a23c; }
    .status-card__header { color: #e6a23c; }
  }

  &--submitted {
    border-left: 4px solid #409eff;
    .status-value { color: #409eff; }
    .status-card__header { color: #409eff; }
  }

  &--approved {
    border-left: 4px solid #67c23a;
    .status-value { color: #67c23a; }
    .status-card__header { color: #67c23a; }
  }
}

.metric-card {
  height: 100%;
  border-radius: 10px;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 4px;

  .metric-card__icon {
    width: 56px;
    height: 56px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;

    &--blue { background: rgba(64, 158, 255, 0.1); color: #409eff; }
    &--green { background: rgba(103, 194, 58, 0.1); color: #67c23a; }
    &--orange { background: rgba(230, 162, 60, 0.1); color: #e6a23c; }
    &--purple { background: rgba(139, 92, 246, 0.1); color: #8b5cf6; }
    &--red { background: rgba(245, 108, 108, 0.1); color: #f56c6c; }
    &--warning { background: rgba(230, 162, 60, 0.1); color: #e6a23c; }
    &--cyan { background: rgba(19, 194, 194, 0.1); color: #13c2c2; }
  }

  .metric-card__content {
    flex: 1;
    min-width: 0;

    .metric-value {
      font-size: 24px;
      font-weight: 700;
      color: #303133;
      line-height: 1.2;
    }

    .metric-label {
      font-size: 13px;
      color: #909399;
      margin-top: 4px;
    }

    .metric-sub {
      font-size: 12px;
      color: #c0c4cc;
      margin-top: 2px;
    }
  }

  &--purple .metric-value { color: #8b5cf6; }
  &--red .metric-value { color: #f56c6c; }
  &--warning .metric-value { color: #e6a23c; }
  &--cyan .metric-value { color: #13c2c2; }
}

.chart-card,
.activity-card,
.overdue-card {
  border-radius: 10px;
  margin-bottom: 16px;

  :deep(.el-card__header) {
    padding: 14px 20px;
    border-bottom: 1px solid #f0f2f5;
  }

  :deep(.el-card__body) {
    padding: 16px 20px;
  }
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;

  .card-title {
    font-size: 15px;
    font-weight: 600;
    color: #303133;
    display: flex;
    align-items: center;
    gap: 6px;

    &--warning {
      color: #e6a23c;
    }
  }
}

.activity-timeline {
  max-height: 200px;
  overflow-y: auto;
  padding-right: 8px;

  :deep(.el-timeline-item__timestamp) {
    font-size: 12px;
    color: #c0c4cc;
  }

  :deep(.el-timeline-item__content) {
    font-size: 13px;
  }
}

.activity-item {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  line-height: 1.5;

  .activity-action {
    font-weight: 500;
    color: #303133;
  }

  .activity-resource {
    color: #606266;
    background: #f5f7fa;
    padding: 1px 6px;
    border-radius: 4px;
    font-size: 12px;
  }

  .activity-detail {
    color: #909399;
    font-size: 12px;
  }
}

.overdue-card {
  :deep(.el-table) {
    border-radius: 0;
  }
}

.config-section {
  margin-bottom: 20px;

  &__title {
    font-size: 14px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 12px;
    padding-bottom: 8px;
    border-bottom: 1px solid #f0f2f5;
  }
}

.config-item {
  padding: 6px 0;
}

@media (max-width: 768px) {
  .dashboard-container {
    padding: 12px;
  }

  .page-header {
    flex-wrap: wrap;
    gap: 8px;

    .page-title {
      font-size: 18px;
    }
  }

  .status-card,
  .metric-card {
    .status-value { font-size: 24px; }
    .metric-card__content .metric-value { font-size: 20px; }
  }

  .activity-timeline {
    max-height: none;
  }
}
</style>
