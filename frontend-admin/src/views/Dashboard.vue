<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">仪表盘</span>
      <div class="header-right">
        <span class="welcome-text">欢迎回来，{{ userStore.realName }}</span>
        <el-button type="primary" plain icon="Setting" @click="openConfigDialog">
          配置卡片
        </el-button>
      </div>
    </div>

    <!-- 个人视角卡片（第一行） -->
    <el-row :gutter="20" class="dashboard-row" v-if="hasFirstRowCards">
      <!-- 本周周报状态 -->
      <el-col v-if="isCardVisible('weekly_status')" :xs="24" :sm="12" :md="6" class="dashboard-col">
        <el-card class="status-card" shadow="hover">
          <div class="card-icon status-icon">
            <el-icon :size="32"><Document /></el-icon>
          </div>
          <div class="card-content">
            <div class="card-label">本周周报状态</div>
            <div class="card-value">
              <el-tag :type="statusTagType" size="large" effect="dark">
                {{ statusText }}
              </el-tag>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 本年度累计JIRA关闭 -->
      <el-col v-if="isCardVisible('jira_metric')" :xs="24" :sm="12" :md="6" class="dashboard-col">
        <el-card class="metric-card" shadow="hover">
          <div class="card-icon jira-icon">
            <el-icon :size="32"><CircleCheck /></el-icon>
          </div>
          <div class="card-content">
            <div class="card-label">本年度JIRA关闭</div>
            <div class="card-value">{{ personalData.yearly_metrics?.jira_closed || 0 }}</div>
          </div>
        </el-card>
      </el-col>

      <!-- 本年度验收用例 -->
      <el-col v-if="isCardVisible('case_metric')" :xs="24" :sm="12" :md="6" class="dashboard-col">
        <el-card class="metric-card" shadow="hover">
          <div class="card-icon case-icon">
            <el-icon :size="32"><Tickets /></el-icon>
          </div>
          <div class="card-content">
            <div class="card-label">本年度验收用例</div>
            <div class="card-value">{{ personalData.yearly_metrics?.acceptance_cases || 0 }}</div>
          </div>
        </el-card>
      </el-col>

      <!-- 本年度报告数量 -->
      <el-col v-if="isCardVisible('report_metric')" :xs="24" :sm="12" :md="6" class="dashboard-col">
        <el-card class="metric-card" shadow="hover">
          <div class="card-icon report-icon">
            <el-icon :size="32"><Files /></el-icon>
          </div>
          <div class="card-content">
            <div class="card-label">本年度报告数量</div>
            <div class="card-value">{{ personalData.yearly_metrics?.report_count || 0 }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 第二行：JIRA趋势 + 操作动态 -->
    <el-row :gutter="20" class="dashboard-row" v-if="hasSecondRowCards">
      <el-col v-if="isCardVisible('jira_trend')" :xs="24" :lg="hasActivityCard ? 16 : 24" class="dashboard-col">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>近 8 周 JIRA 关闭趋势</span>
            </div>
          </template>
          <div v-loading="loading" class="chart-container">
            <v-chart v-if="jiraTrendOption" class="chart" :option="jiraTrendOption" autoresize />
          </div>
        </el-card>
      </el-col>

      <el-col v-if="isCardVisible('recent_activities')" :xs="24" :lg="hasJiraTrendCard ? 8 : 24" class="dashboard-col">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>最近操作动态</span>
            </div>
          </template>
          <div v-loading="loading" class="activity-list">
            <div v-if="recentActivities?.length" class="activity-items">
              <div v-for="item in recentActivities" :key="item.id" class="activity-item">
                <div class="activity-icon">
                  <el-icon><Operation /></el-icon>
                </div>
                <div class="activity-content">
                  <div class="activity-text">{{ formatActivity(item) }}</div>
                  <div class="activity-time">{{ formatTime(item.created_at) }}</div>
                </div>
              </div>
            </div>
            <el-empty v-else description="暂无操作记录" :image-size="80" />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 管理员视图 -->
    <template v-if="userStore.isAdmin">
      <el-divider v-if="hasAdminCards" content-position="left">团队概览</el-divider>

      <!-- 管理员统计卡片 -->
      <el-row :gutter="20" class="dashboard-row" v-if="hasAdminFirstRowCards">
        <el-col v-if="isCardVisible('submit_rate')" :xs="24" :sm="12" :md="8" class="dashboard-col">
          <el-card class="admin-card submit-rate" shadow="hover">
            <div class="card-icon">
              <el-icon :size="32"><DataLine /></el-icon>
            </div>
            <div class="card-content">
              <div class="card-label">本周提交率</div>
              <div class="card-value">{{ adminData.weekly_submit_rate?.rate || 0 }}%</div>
              <div class="card-subtext">
                {{ adminData.weekly_submit_rate?.submitted || 0 }} / {{ adminData.weekly_submit_rate?.total || 0 }} 人
              </div>
            </div>
          </el-card>
        </el-col>

        <el-col v-if="isCardVisible('pending_approval')" :xs="24" :sm="12" :md="8" class="dashboard-col">
          <el-card class="admin-card pending-card" shadow="hover">
            <div class="card-icon">
              <el-icon :size="32"><Clock /></el-icon>
            </div>
            <div class="card-content">
              <div class="card-label">待审批数量</div>
              <div class="card-value">{{ adminData.pending_approval_count || 0 }}</div>
              <div class="card-subtext">份周报等待审核</div>
            </div>
          </el-card>
        </el-col>

        <el-col v-if="isCardVisible('overdue_count')" :xs="24" :sm="12" :md="8" class="dashboard-col">
          <el-card class="admin-card overdue-card" shadow="hover">
            <div class="card-icon">
              <el-icon :size="32"><Warning /></el-icon>
            </div>
            <div class="card-content">
              <div class="card-label">逾期未提交</div>
              <div class="card-value">{{ adminData.overdue_users?.length || 0 }}</div>
              <div class="card-subtext">人未按时提交</div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 团队进度 + 工作量趋势 -->
      <el-row :gutter="20" class="dashboard-row" v-if="hasAdminSecondRowCards">
        <el-col v-if="isCardVisible('team_progress')" :xs="24" :lg="hasWorkloadTrendCard ? 10 : 24" class="dashboard-col">
          <el-card shadow="hover">
            <template #header>
              <div class="card-header">
                <span>各团队提交进度</span>
              </div>
            </template>
            <div v-loading="adminLoading" class="chart-container">
              <v-chart v-if="teamProgressOption" class="chart" :option="teamProgressOption" autoresize />
            </div>
          </el-card>
        </el-col>

        <el-col v-if="isCardVisible('workload_trend')" :xs="24" :lg="hasTeamProgressCard ? 14 : 24" class="dashboard-col">
          <el-card shadow="hover">
            <template #header>
              <div class="card-header">
                <span>近 30 天团队工作量趋势</span>
              </div>
            </template>
            <div v-loading="adminLoading" class="chart-container">
              <v-chart v-if="workloadTrendOption" class="chart" :option="workloadTrendOption" autoresize />
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 逾期未提交人员名单 -->
      <el-row :gutter="20" class="dashboard-row" v-if="isCardVisible('overdue_list') && adminData.overdue_users?.length">
        <el-col :span="24" class="dashboard-col">
          <el-card shadow="hover">
            <template #header>
              <div class="card-header">
                <span>逾期未提交人员名单</span>
                <el-tag type="danger" size="small">{{ adminData.overdue_users.length }} 人</el-tag>
              </div>
            </template>
            <div v-loading="adminLoading" class="overdue-list">
              <el-table :data="adminData.overdue_users" stripe size="small">
                <el-table-column prop="real_name" label="姓名" min-width="120" />
                <el-table-column prop="team" label="团队" min-width="150" />
                <el-table-column prop="username" label="账号" min-width="150" />
              </el-table>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </template>

    <!-- 卡片配置对话框 -->
    <el-dialog v-model="showConfigDialog" title="仪表盘卡片配置" width="500px">
      <el-tabs v-model="activeTab">
        <el-tab-pane label="个人卡片" name="personal">
          <el-checkbox-group v-model="tempConfig.personal">
            <div class="card-config-list">
              <div v-for="card in personalCards" :key="card.key" class="card-config-item">
                <el-checkbox :value="card.key" :label="card.key">
                  <span class="card-config-name">{{ card.name }}</span>
                  <span class="card-config-desc">{{ card.description }}</span>
                </el-checkbox>
              </div>
            </div>
          </el-checkbox-group>
        </el-tab-pane>
        <el-tab-pane v-if="userStore.isAdmin" label="管理员卡片" name="admin">
          <el-checkbox-group v-model="tempConfig.admin">
            <div class="card-config-list">
              <div v-for="card in adminCards" :key="card.key" class="card-config-item">
                <el-checkbox :value="card.key" :label="card.key">
                  <span class="card-config-name">{{ card.name }}</span>
                  <span class="card-config-desc">{{ card.description }}</span>
                </el-checkbox>
              </div>
            </div>
          </el-checkbox-group>
        </el-tab-pane>
      </el-tabs>
      <template #footer>
        <el-button @click="resetConfig">恢复默认</el-button>
        <el-button @click="showConfigDialog = false">取消</el-button>
        <el-button type="primary" @click="saveConfig">保存配置</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, reactive } from 'vue'
import { useRouter } from 'vue-router'
import dayjs from 'dayjs'
import * as echarts from 'echarts'
import VChart from 'vue-echarts'
import { useUserStore } from '@/stores/user'
import { dashboardApi } from '@/api'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const adminLoading = ref(false)
const personalData = ref({})
const adminData = ref({})
const showConfigDialog = ref(false)
const activeTab = ref('personal')

const STORAGE_KEY = 'dashboard_card_config'

const personalCards = [
  { key: 'weekly_status', name: '本周周报状态', description: '显示本周周报的填写状态' },
  { key: 'jira_metric', name: '本年度JIRA关闭', description: '本年度累计关闭的JIRA数量' },
  { key: 'case_metric', name: '本年度验收用例', description: '本年度累计编写的验收用例数' },
  { key: 'report_metric', name: '本年度报告数量', description: '本年度累计编写的报告数量' },
  { key: 'jira_trend', name: '近8周JIRA趋势', description: '近8周JIRA关闭数趋势图' },
  { key: 'recent_activities', name: '最近操作动态', description: '最近5条操作记录' },
]

const adminCards = [
  { key: 'submit_rate', name: '本周提交率', description: '全团队本周周报提交率' },
  { key: 'pending_approval', name: '待审批数量', description: '等待审批的周报数量' },
  { key: 'overdue_count', name: '逾期未提交', description: '逾期未提交周报的人数' },
  { key: 'team_progress', name: '各团队提交进度', description: '各团队周报提交进度条形图' },
  { key: 'workload_trend', name: '团队工作量趋势', description: '近30天团队工作量趋势图' },
  { key: 'overdue_list', name: '逾期人员名单', description: '逾期未提交人员详细列表' },
]

const defaultConfig = {
  personal: ['weekly_status', 'jira_metric', 'case_metric', 'report_metric', 'jira_trend', 'recent_activities'],
  admin: ['submit_rate', 'pending_approval', 'overdue_count', 'team_progress', 'workload_trend', 'overdue_list'],
}

const cardConfig = reactive({
  personal: [...defaultConfig.personal],
  admin: [...defaultConfig.admin],
})

const tempConfig = reactive({
  personal: [],
  admin: [],
})

function loadConfig() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved) {
      const parsed = JSON.parse(saved)
      cardConfig.personal = parsed.personal || [...defaultConfig.personal]
      cardConfig.admin = parsed.admin || [...defaultConfig.admin]
    }
  } catch (e) {
    console.error('Failed to load dashboard config:', e)
  }
}

function saveConfig() {
  cardConfig.personal = [...tempConfig.personal]
  cardConfig.admin = [...tempConfig.admin]
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({
      personal: cardConfig.personal,
      admin: cardConfig.admin,
    }))
  } catch (e) {
    console.error('Failed to save dashboard config:', e)
  }
  showConfigDialog.value = false
}

function resetConfig() {
  tempConfig.personal = [...defaultConfig.personal]
  tempConfig.admin = [...defaultConfig.admin]
}

function openConfigDialog() {
  tempConfig.personal = [...cardConfig.personal]
  tempConfig.admin = [...cardConfig.admin]
  showConfigDialog.value = true
}

function isCardVisible(key) {
  if (adminCards.some(c => c.key === key)) {
    return cardConfig.admin.includes(key)
  }
  return cardConfig.personal.includes(key)
}

const hasFirstRowCards = computed(() => {
  return ['weekly_status', 'jira_metric', 'case_metric', 'report_metric'].some(k => isCardVisible(k))
})

const hasSecondRowCards = computed(() => {
  return ['jira_trend', 'recent_activities'].some(k => isCardVisible(k))
})

const hasActivityCard = computed(() => isCardVisible('recent_activities'))
const hasJiraTrendCard = computed(() => isCardVisible('jira_trend'))

const hasAdminCards = computed(() => {
  return adminCards.some(c => isCardVisible(c.key))
})

const hasAdminFirstRowCards = computed(() => {
  return ['submit_rate', 'pending_approval', 'overdue_count'].some(k => isCardVisible(k))
})

const hasAdminSecondRowCards = computed(() => {
  return ['team_progress', 'workload_trend'].some(k => isCardVisible(k))
})

const hasTeamProgressCard = computed(() => isCardVisible('team_progress'))
const hasWorkloadTrendCard = computed(() => isCardVisible('workload_trend'))

const statusText = computed(() => {
  const status = personalData.value.weekly_report_status
  const map = {
    not_filled: '未填写',
    draft: '草稿',
    submitted: '已提交',
    approved: '已通过',
  }
  return map[status] || '未填写'
})

const statusTagType = computed(() => {
  const status = personalData.value.weekly_report_status
  const map = {
    not_filled: 'info',
    draft: 'warning',
    submitted: 'primary',
    approved: 'success',
  }
  return map[status] || 'info'
})

const recentActivities = computed(() => {
  const activities = personalData.value.recent_activities || []
  return activities.slice(0, 5)
})

const jiraTrendOption = computed(() => {
  const trend = personalData.value.jira_trend
  if (!trend || !trend.length) return null

  return {
    tooltip: {
      trigger: 'axis',
      formatter: '{b}<br/>关闭数: {c}',
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '10%',
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: trend.map(item => item.week.replace(/^\d+-W/, '第') + '周'),
      axisLabel: {
        fontSize: 11,
        color: '#909399',
      },
      axisLine: {
        lineStyle: { color: '#ebeef5' },
      },
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        fontSize: 11,
        color: '#909399',
      },
      splitLine: {
        lineStyle: { color: '#f5f7fa' },
      },
    },
    series: [
      {
        name: 'JIRA关闭数',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        data: trend.map(item => item.closed_count),
        lineStyle: {
          width: 3,
          color: '#409eff',
        },
        itemStyle: {
          color: '#409eff',
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
            { offset: 1, color: 'rgba(64, 158, 255, 0.05)' },
          ]),
        },
      },
    ],
  }
})

const teamProgressOption = computed(() => {
  const progress = adminData.value.team_progress
  if (!progress || !progress.length) return null

  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: params => {
        const data = params[0]
        return `${data.name}<br/>提交率: ${data.value}%`
      },
    },
    grid: {
      left: '3%',
      right: '8%',
      bottom: '3%',
      top: '3%',
      containLabel: true,
    },
    xAxis: {
      type: 'value',
      max: 100,
      axisLabel: {
        formatter: '{value}%',
        fontSize: 11,
        color: '#909399',
      },
      splitLine: {
        lineStyle: { color: '#f5f7fa' },
      },
    },
    yAxis: {
      type: 'category',
      data: progress.map(item => item.team).reverse(),
      axisLabel: {
        fontSize: 12,
        color: '#606266',
      },
      axisLine: { show: false },
      axisTick: { show: false },
    },
    series: [
      {
        type: 'bar',
        data: progress.map(item => item.rate).reverse(),
        barWidth: 16,
        label: {
          show: true,
          position: 'right',
          formatter: '{c}%',
          fontSize: 11,
          color: '#606266',
        },
        itemStyle: {
          borderRadius: [0, 8, 8, 0],
          color: params => {
            const rate = params.value
            if (rate >= 90) return '#67c23a'
            if (rate >= 70) return '#409eff'
            if (rate >= 50) return '#e6a23c'
            return '#f56c6c'
          },
        },
      },
    ],
  }
})

const workloadTrendOption = computed(() => {
  const trend = adminData.value.workload_trend
  if (!trend || !trend.length) return null

  return {
    tooltip: {
      trigger: 'axis',
    },
    legend: {
      data: ['JIRA关闭', '报告数量'],
      top: 0,
      right: 0,
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '15%',
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: trend.map(item => item.week.replace(/^\d+-W/, '第') + '周'),
      axisLabel: {
        fontSize: 11,
        color: '#909399',
      },
      axisLine: {
        lineStyle: { color: '#ebeef5' },
      },
    },
    yAxis: [
      {
        type: 'value',
        name: 'JIRA关闭',
        axisLabel: {
          fontSize: 11,
          color: '#909399',
        },
        splitLine: {
          lineStyle: { color: '#f5f7fa' },
        },
      },
      {
        type: 'value',
        name: '报告数量',
        axisLabel: {
          fontSize: 11,
          color: '#909399',
        },
        splitLine: { show: false },
      },
    ],
    series: [
      {
        name: 'JIRA关闭',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        data: trend.map(item => item.jira_closed),
        lineStyle: { width: 3, color: '#409eff' },
        itemStyle: { color: '#409eff' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(64, 158, 255, 0.2)' },
            { offset: 1, color: 'rgba(64, 158, 255, 0.02)' },
          ]),
        },
      },
      {
        name: '报告数量',
        type: 'line',
        yAxisIndex: 1,
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        data: trend.map(item => item.report_count),
        lineStyle: { width: 3, color: '#67c23a' },
        itemStyle: { color: '#67c23a' },
      },
    ],
  }
})

function formatActivity(item) {
  const actionMap = {
    CREATE: '创建了',
    UPDATE: '更新了',
    DELETE: '删除了',
    LOGIN: '登录系统',
  }
  const resourceMap = {
    workload: '工作量记录',
    user: '用户',
  }
  const action = actionMap[item.action] || item.action
  const resource = resourceMap[item.resource] || item.resource
  if (item.action === 'LOGIN') {
    return action
  }
  return `${action}${resource} #${item.resource_id || ''}`
}

function formatTime(time) {
  if (!time) return ''
  return dayjs(time).format('MM-DD HH:mm')
}

async function loadPersonalData() {
  loading.value = true
  try {
    personalData.value = await dashboardApi.personal()
  } finally {
    loading.value = false
  }
}

async function loadAdminData() {
  if (!userStore.isAdmin) return
  adminLoading.value = true
  try {
    adminData.value = await dashboardApi.admin()
  } finally {
    adminLoading.value = false
  }
}

onMounted(() => {
  loadConfig()
  loadPersonalData()
  if (userStore.isAdmin) {
    loadAdminData()
  }
})
</script>

<style lang="scss" scoped>
.page-header {
  .header-right {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .welcome-text {
    font-size: 14px;
    color: #909399;
    font-weight: normal;
  }
}

.dashboard-row {
  margin-bottom: 20px;

  &:last-child {
    margin-bottom: 0;
  }
}

.dashboard-col {
  margin-bottom: 20px;

  &:last-child {
    margin-bottom: 0;
  }
}

:deep(.el-card) {
  height: 100%;
  border-radius: 8px;

  .el-card__header {
    padding: 16px 20px;
    border-bottom: 1px solid #ebeef5;
  }

  .el-card__body {
    padding: 20px;
  }
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-weight: 600;
  color: #303133;
}

/* 状态卡片和指标卡片 */
.status-card,
.metric-card,
.admin-card {
  .el-card__body {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 20px;
  }

  .card-icon {
    width: 56px;
    height: 56px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    color: #fff;
  }

  .card-content {
    flex: 1;
    min-width: 0;
  }

  .card-label {
    font-size: 13px;
    color: #909399;
    margin-bottom: 6px;
  }

  .card-value {
    font-size: 24px;
    font-weight: 600;
    color: #303133;
    line-height: 1.2;
  }
}

.status-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.jira-icon {
  background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%);
}

.case-icon {
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
}

.report-icon {
  background: linear-gradient(135deg, #e6a23c 0%, #ebb563 100%);
}

.submit-rate .card-icon {
  background: linear-gradient(135deg, #409eff 0%, #36cfc9 100%);
}

.pending-card .card-icon {
  background: linear-gradient(135deg, #e6a23c 0%, #f0c78a 100%);
}

.overdue-card .card-icon {
  background: linear-gradient(135deg, #f56c6c 0%, #f78989 100%);
}

.admin-card {
  .card-subtext {
    font-size: 12px;
    color: #909399;
    margin-top: 4px;
  }
}

/* 图表容器 */
.chart-container {
  width: 100%;
  height: 280px;
}

.chart {
  width: 100%;
  height: 100%;
}

/* 操作动态 */
.activity-list {
  min-height: 280px;
}

.activity-items {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.activity-item {
  display: flex;
  gap: 12px;
  align-items: flex-start;

  .activity-icon {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: #ecf5ff;
    color: #409eff;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .activity-content {
    flex: 1;
    min-width: 0;
  }

  .activity-text {
    font-size: 13px;
    color: #606266;
    line-height: 1.5;
    margin-bottom: 2px;
  }

  .activity-time {
    font-size: 12px;
    color: #c0c4cc;
  }
}

/* 逾期列表 */
.overdue-list {
  :deep(.el-table) {
    border-radius: 4px;
  }
}

/* 卡片配置对话框 */
.card-config-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.card-config-item {
  :deep(.el-checkbox__label) {
    display: flex;
    flex-direction: column;
    padding-left: 8px;
    line-height: 1.4;
  }
}

.card-config-name {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.card-config-desc {
  font-size: 12px;
  color: #909399;
  margin-top: 2px;
}

/* 响应式 */
@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;

    .header-right {
      width: 100%;
      justify-content: space-between;
    }
  }

  .chart-container {
    height: 220px;
  }

  .activity-list {
    min-height: 220px;
  }

  .status-card,
  .metric-card,
  .admin-card {
    .card-icon {
      width: 48px;
      height: 48px;

      :deep(.el-icon) {
        font-size: 24px !important;
      }
    }

    .card-value {
      font-size: 20px;
    }
  }
}
</style>
