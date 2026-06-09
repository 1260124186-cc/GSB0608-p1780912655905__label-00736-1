<template>
  <div class="page-container dashboard">
    <div class="page-header">
      <span class="page-title">仪表盘</span>
      <div class="header-meta">
        <span class="welcome">欢迎回来，{{ userStore.realName }}</span>
        <el-tag v-if="personal" size="small" effect="plain">{{ personal.week_label }}</el-tag>
        <el-popover placement="bottom-end" :width="280" trigger="click">
          <template #reference>
            <el-button icon="Setting" size="small">卡片配置</el-button>
          </template>
          <div class="card-config">
            <div class="card-config__title">个人视角</div>
            <el-checkbox-group v-model="visibleCards">
              <el-checkbox
                v-for="opt in personalCardOptions"
                :key="opt.key"
                :value="opt.key"
                class="card-config__item"
              >{{ opt.label }}</el-checkbox>
            </el-checkbox-group>
            <template v-if="userStore.isAdmin">
              <div class="card-config__title">管理员视角</div>
              <el-checkbox-group v-model="visibleCards">
                <el-checkbox
                  v-for="opt in adminCardOptions"
                  :key="opt.key"
                  :value="opt.key"
                  class="card-config__item"
                >{{ opt.label }}</el-checkbox>
              </el-checkbox-group>
            </template>
            <div class="card-config__footer">
              <el-button size="small" link @click="resetCards">重置</el-button>
            </div>
          </div>
        </el-popover>
        <el-button icon="Refresh" size="small" @click="loadAll">刷新</el-button>
      </div>
    </div>

    <!-- ============ 个人视角 ============ -->
    <div v-if="hasAnyPersonalCard" class="section-block">
      <div class="section-title">个人视角</div>

      <!-- 顶部信息卡片行 -->
      <el-row v-if="hasAnyMetricCard" :gutter="16" class="row-mb">
        <el-col v-if="isVisible('week_status')" :xs="24" :sm="12" :md="8" :lg="6">
          <div class="info-card info-card--week" v-loading="loadingPersonal">
            <div class="info-card__label">本周周报状态</div>
            <div class="info-card__value">
              <el-tag v-if="personal" :type="weekStatusTag.type" size="large" effect="dark">
                {{ weekStatusTag.label }}
              </el-tag>
              <span v-else class="placeholder">--</span>
            </div>
            <div class="info-card__desc">{{ personal?.week_label || '加载中...' }}</div>
          </div>
        </el-col>
        <el-col v-if="isVisible('ytd_jira_closed')" :xs="12" :sm="6" :md="4" :lg="4">
          <div class="info-card info-card--blue" v-loading="loadingPersonal">
            <div class="info-card__label">JIRA关闭</div>
            <div class="info-card__value">{{ personal?.ytd?.jira_closed ?? 0 }}</div>
            <div class="info-card__desc">{{ personal?.ytd_year }} 年累计</div>
          </div>
        </el-col>
        <el-col v-if="isVisible('ytd_jira_issue')" :xs="12" :sm="6" :md="4" :lg="4">
          <div class="info-card info-card--orange" v-loading="loadingPersonal">
            <div class="info-card__label">新增问题</div>
            <div class="info-card__value">{{ personal?.ytd?.jira_new_issue ?? 0 }}</div>
            <div class="info-card__desc">{{ personal?.ytd_year }} 年累计</div>
          </div>
        </el-col>
        <el-col v-if="isVisible('ytd_acceptance')" :xs="12" :sm="6" :md="4" :lg="4">
          <div class="info-card info-card--green" v-loading="loadingPersonal">
            <div class="info-card__label">验收用例</div>
            <div class="info-card__value">{{ personal?.ytd?.acceptance_cases ?? 0 }}</div>
            <div class="info-card__desc">{{ personal?.ytd_year }} 年累计</div>
          </div>
        </el-col>
        <el-col v-if="isVisible('ytd_report')" :xs="12" :sm="6" :md="4" :lg="3">
          <div class="info-card info-card--purple" v-loading="loadingPersonal">
            <div class="info-card__label">报告</div>
            <div class="info-card__value">{{ personal?.ytd?.report_total ?? 0 }}</div>
            <div class="info-card__desc">{{ personal?.ytd_year }} 年累计</div>
          </div>
        </el-col>
        <el-col v-if="isVisible('ytd_record')" :xs="12" :sm="6" :md="4" :lg="3">
          <div class="info-card info-card--gray" v-loading="loadingPersonal">
            <div class="info-card__label">记录数</div>
            <div class="info-card__value">{{ personal?.ytd?.record_count ?? 0 }}</div>
            <div class="info-card__desc">{{ personal?.ytd_year }} 年累计</div>
          </div>
        </el-col>
      </el-row>

      <!-- 折线迷你图 + 操作动态 -->
      <el-row v-if="isVisible('jira_trend') || isVisible('recent_logs')" :gutter="16">
        <el-col v-if="isVisible('jira_trend')" :xs="24" :md="isVisible('recent_logs') ? 14 : 24" :lg="isVisible('recent_logs') ? 14 : 24">
          <div class="card chart-card">
            <div class="card-title">近 8 周 JIRA 关闭数</div>
            <template v-if="personal && personal.jira_closed_trend?.length">
              <v-chart :option="jiraTrendOption" style="height: 240px" autoresize />
            </template>
            <el-empty v-else description="暂无数据" :image-size="80" />
          </div>
        </el-col>
        <el-col v-if="isVisible('recent_logs')" :xs="24" :md="isVisible('jira_trend') ? 10 : 24" :lg="isVisible('jira_trend') ? 10 : 24">
          <div class="card recent-card" v-loading="loadingPersonal">
            <div class="card-title">最近操作动态</div>
            <el-timeline v-if="personal?.recent_logs?.length">
              <el-timeline-item
                v-for="log in personal.recent_logs"
                :key="log.id"
                :timestamp="formatTime(log.created_at)"
                placement="top"
                :color="actionColor(log.action)"
              >
                <div class="log-line">
                  <el-tag size="small" :type="actionTagType(log.action)">{{ actionLabel(log.action) }}</el-tag>
                  <span class="log-resource">{{ resourceLabel(log.resource) }}</span>
                  <span v-if="log.detail" class="log-detail">{{ log.detail }}</span>
                </div>
              </el-timeline-item>
            </el-timeline>
            <el-empty v-else description="暂无操作记录" :image-size="80" />
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- ============ 管理员视角 ============ -->
    <div v-if="userStore.isAdmin && hasAnyAdminCard" class="section-block">
      <div class="section-title">管理员视角</div>

      <!-- 关键指标 -->
      <el-row v-if="hasAnyAdminMetricCard" :gutter="16" class="row-mb">
        <el-col v-if="isVisible('admin_submit_rate')" :xs="24" :sm="12" :md="8" :lg="8">
          <div class="card admin-metric-card" v-loading="loadingAdmin">
            <div class="card-title">本周提交率</div>
            <div class="metric-row">
              <div class="metric-main">
                <span class="metric-num">{{ admin?.submission_rate?.rate ?? 0 }}<small>%</small></span>
                <div class="metric-sub">
                  已提交 {{ admin?.submission_rate?.submitted ?? 0 }} / 应提交 {{ admin?.submission_rate?.total ?? 0 }}
                </div>
              </div>
              <el-progress
                type="circle"
                :percentage="admin?.submission_rate?.rate ?? 0"
                :width="84"
                :stroke-width="8"
                :color="rateColor(admin?.submission_rate?.rate ?? 0)"
              />
            </div>
          </div>
        </el-col>
        <el-col v-if="isVisible('admin_pending')" :xs="12" :sm="6" :md="8" :lg="8">
          <div class="card admin-metric-card" v-loading="loadingAdmin">
            <div class="card-title">待审批数量</div>
            <div class="metric-row">
              <div class="metric-main">
                <span class="metric-num metric-num--orange">{{ admin?.pending_count ?? 0 }}</span>
                <div class="metric-sub">需要审核的周报</div>
              </div>
              <el-icon :size="48" color="#e6a23c"><Document /></el-icon>
            </div>
          </div>
        </el-col>
        <el-col v-if="isVisible('admin_overdue_count')" :xs="12" :sm="6" :md="8" :lg="8">
          <div class="card admin-metric-card" v-loading="loadingAdmin">
            <div class="card-title">逾期未提交</div>
            <div class="metric-row">
              <div class="metric-main">
                <span class="metric-num metric-num--red">{{ admin?.overdue_users?.length ?? 0 }}</span>
                <div class="metric-sub">人员需要提醒</div>
              </div>
              <el-icon :size="48" color="#f56c6c"><WarningFilled /></el-icon>
            </div>
          </div>
        </el-col>
      </el-row>

      <!-- 团队进度 + 工作量趋势 -->
      <el-row v-if="isVisible('admin_team_progress') || isVisible('admin_workload_trend')" :gutter="16" class="row-mb">
        <el-col v-if="isVisible('admin_team_progress')" :xs="24" :lg="isVisible('admin_workload_trend') ? 12 : 24">
          <div class="card chart-card">
            <div class="card-title">各团队提交进度</div>
            <template v-if="admin?.team_progress?.length">
              <v-chart :option="teamProgressOption" :style="teamChartStyle" autoresize />
            </template>
            <el-empty v-else description="暂无团队数据" :image-size="80" />
          </div>
        </el-col>
        <el-col v-if="isVisible('admin_workload_trend')" :xs="24" :lg="isVisible('admin_team_progress') ? 12 : 24">
          <div class="card chart-card">
            <div class="card-title">近 30 天团队工作量趋势</div>
            <template v-if="admin?.workload_trend?.length">
              <v-chart :option="workloadTrendOption" style="height: 320px" autoresize />
            </template>
            <el-empty v-else description="暂无数据" :image-size="80" />
          </div>
        </el-col>
      </el-row>

      <!-- 逾期人员名单 -->
      <div v-if="isVisible('admin_overdue_list')" class="card">
        <div class="card-title">
          逾期未提交人员名单
          <span class="title-sub">（上周仍未提交）</span>
        </div>
        <el-table
          :data="admin?.overdue_users || []"
          v-loading="loadingAdmin"
          stripe
          border
          empty-text="暂无逾期人员"
          style="width: 100%"
          max-height="320"
        >
          <el-table-column type="index" label="#" width="60" align="center" />
          <el-table-column prop="real_name" label="姓名" min-width="120" />
          <el-table-column prop="username" label="账号" min-width="120" />
          <el-table-column prop="team" label="团队" min-width="120" />
          <el-table-column prop="overdue_week" label="逾期周次" min-width="140" />
          <el-table-column label="操作" width="120" align="center">
            <template #default="{ row }">
              <el-tag type="danger" size="small">需提醒</el-tag>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <!-- 空状态：所有卡片都被隐藏 -->
    <el-empty
      v-if="!hasAnyPersonalCard && !(userStore.isAdmin && hasAnyAdminCard)"
      description="所有卡片均被隐藏，请打开「卡片配置」开启需要查看的卡片"
    />
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'
import { dashboardApi } from '@/api'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

const personal = ref(null)
const admin = ref(null)
const loadingPersonal = ref(false)
const loadingAdmin = ref(false)

// ----------- 卡片可配置 -----------
const personalCardOptions = [
  { key: 'week_status', label: '本周周报状态' },
  { key: 'ytd_jira_closed', label: '年度 JIRA 关闭数' },
  { key: 'ytd_jira_issue', label: '年度新增问题数' },
  { key: 'ytd_acceptance', label: '年度验收用例数' },
  { key: 'ytd_report', label: '年度报告数' },
  { key: 'ytd_record', label: '年度记录数' },
  { key: 'jira_trend', label: '近 8 周 JIRA 关闭折线' },
  { key: 'recent_logs', label: '最近操作动态' },
]
const adminCardOptions = [
  { key: 'admin_submit_rate', label: '本周提交率' },
  { key: 'admin_pending', label: '待审批数量' },
  { key: 'admin_overdue_count', label: '逾期未提交人数' },
  { key: 'admin_team_progress', label: '各团队提交进度' },
  { key: 'admin_workload_trend', label: '近 30 天工作量趋势' },
  { key: 'admin_overdue_list', label: '逾期未提交名单' },
]
const ALL_CARD_KEYS = [
  ...personalCardOptions.map(o => o.key),
  ...adminCardOptions.map(o => o.key),
]
const STORAGE_KEY = 'dashboard_visible_cards'

function loadVisibleCards() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw) {
      const parsed = JSON.parse(raw)
      if (Array.isArray(parsed)) {
        // 过滤掉无效 key
        return parsed.filter(k => ALL_CARD_KEYS.includes(k))
      }
    }
  } catch (e) { /* ignore */ }
  return [...ALL_CARD_KEYS]
}

const visibleCards = ref(loadVisibleCards())

watch(visibleCards, (val) => {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(val))
}, { deep: true })

function isVisible(key) {
  return visibleCards.value.includes(key)
}
function resetCards() {
  visibleCards.value = [...ALL_CARD_KEYS]
  ElMessage.success('已重置为默认显示')
}

const PERSONAL_KEYS = personalCardOptions.map(o => o.key)
const ADMIN_KEYS = adminCardOptions.map(o => o.key)
const METRIC_KEYS = ['week_status', 'ytd_jira_closed', 'ytd_jira_issue', 'ytd_acceptance', 'ytd_report', 'ytd_record']
const ADMIN_METRIC_KEYS = ['admin_submit_rate', 'admin_pending', 'admin_overdue_count']

const hasAnyPersonalCard = computed(() => PERSONAL_KEYS.some(k => isVisible(k)))
const hasAnyAdminCard = computed(() => ADMIN_KEYS.some(k => isVisible(k)))
const hasAnyMetricCard = computed(() => METRIC_KEYS.some(k => isVisible(k)))
const hasAnyAdminMetricCard = computed(() => ADMIN_METRIC_KEYS.some(k => isVisible(k)))

// ----------- 状态映射 -----------
const STATUS_MAP = {
  empty: { label: '未填写', type: 'info' },
  draft: { label: '草稿', type: 'warning' },
  submitted: { label: '已提交', type: 'primary' },
  approved: { label: '已通过', type: 'success' },
  rejected: { label: '已驳回', type: 'danger' },
}

const weekStatusTag = computed(() => {
  const s = personal.value?.week_status || 'empty'
  return STATUS_MAP[s] || STATUS_MAP.empty
})

// ----------- 操作日志 -----------
const ACTION_MAP = {
  create: { label: '新建', type: 'success', color: '#67c23a' },
  update: { label: '修改', type: 'warning', color: '#e6a23c' },
  delete: { label: '删除', type: 'danger', color: '#f56c6c' },
  submit: { label: '提交', type: 'primary', color: '#409eff' },
  approve: { label: '审批', type: 'success', color: '#67c23a' },
  reject: { label: '驳回', type: 'danger', color: '#f56c6c' },
  export: { label: '导出', type: 'info', color: '#909399' },
  login: { label: '登录', type: 'info', color: '#909399' },
}
function actionLabel(a) { return ACTION_MAP[a]?.label || a }
function actionTagType(a) { return ACTION_MAP[a]?.type || 'info' }
function actionColor(a) { return ACTION_MAP[a]?.color || '#dcdfe6' }

const RESOURCE_MAP = {
  workload: '工作量记录',
  user: '用户',
  report: '报告',
  jira: 'JIRA',
  acceptance: '验收',
  export: '导出',
  auth: '账号',
}
function resourceLabel(r) { return RESOURCE_MAP[r] || r || '' }

function formatTime(t) {
  if (!t) return ''
  return dayjs(t).format('MM-DD HH:mm')
}

function rateColor(rate) {
  if (rate >= 90) return '#67c23a'
  if (rate >= 60) return '#409eff'
  if (rate >= 30) return '#e6a23c'
  return '#f56c6c'
}

// ----------- 图表配置 -----------
const jiraTrendOption = computed(() => {
  const data = personal.value?.jira_closed_trend || []
  return {
    tooltip: { trigger: 'axis' },
    grid: { top: 16, right: 16, bottom: 24, left: 8, containLabel: true },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: data.map(d => d.label),
      axisLabel: { fontSize: 11, rotate: 30 },
    },
    yAxis: { type: 'value', minInterval: 1 },
    series: [{
      name: 'JIRA 关闭',
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 6,
      data: data.map(d => d.value),
      itemStyle: { color: '#409eff' },
      lineStyle: { width: 2 },
      areaStyle: {
        color: {
          type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(64,158,255,0.35)' },
            { offset: 1, color: 'rgba(64,158,255,0.02)' },
          ],
        },
      },
    }],
  }
})

const teamChartStyle = computed(() => {
  const n = admin.value?.team_progress?.length || 0
  return { height: `${Math.max(280, n * 44)}px` }
})

const teamProgressOption = computed(() => {
  const list = admin.value?.team_progress || []
  const teams = list.map(t => t.team)
  const submitted = list.map(t => t.submitted)
  const remain = list.map(t => Math.max(t.total - t.submitted, 0))
  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: (params) => {
        const i = params[0].dataIndex
        const item = list[i]
        return `${item.team}<br/>已提交：${item.submitted} / ${item.total}<br/>提交率：${item.rate}%`
      },
    },
    legend: { bottom: 0, data: ['已提交', '未提交'] },
    grid: { top: 16, right: 24, bottom: 36, left: 8, containLabel: true },
    xAxis: { type: 'value', minInterval: 1 },
    yAxis: {
      type: 'category',
      data: teams,
      axisLabel: { fontSize: 12 },
    },
    series: [
      {
        name: '已提交',
        type: 'bar',
        stack: 'team',
        data: submitted,
        itemStyle: { color: '#67c23a' },
        barMaxWidth: 22,
        label: { show: true, position: 'insideRight', color: '#fff', fontSize: 11 },
      },
      {
        name: '未提交',
        type: 'bar',
        stack: 'team',
        data: remain,
        itemStyle: { color: '#f0f2f5' },
        barMaxWidth: 22,
      },
    ],
  }
})

const workloadTrendOption = computed(() => {
  const data = admin.value?.workload_trend || []
  const labels = data.map(d => d.label)
  return {
    tooltip: { trigger: 'axis' },
    legend: { bottom: 0 },
    grid: { top: 24, right: 16, bottom: 40, left: 8, containLabel: true },
    xAxis: {
      type: 'category',
      data: labels,
      axisLabel: { fontSize: 11, rotate: 20 },
    },
    yAxis: { type: 'value', minInterval: 1 },
    series: [
      {
        name: 'JIRA关闭',
        type: 'line',
        smooth: true,
        data: data.map(d => d.jira_closed),
        itemStyle: { color: '#409eff' },
      },
      {
        name: '验收用例',
        type: 'line',
        smooth: true,
        data: data.map(d => d.acceptance_cases),
        itemStyle: { color: '#67c23a' },
      },
      {
        name: '报告',
        type: 'line',
        smooth: true,
        data: data.map(d => d.report_total),
        itemStyle: { color: '#8b5cf6' },
      },
    ],
  }
})

// ----------- 数据加载 -----------
async function loadPersonal() {
  loadingPersonal.value = true
  try {
    personal.value = await dashboardApi.personal()
  } catch (e) {
    ElMessage.error('个人仪表盘加载失败')
  } finally {
    loadingPersonal.value = false
  }
}

async function loadAdmin() {
  if (!userStore.isAdmin) return
  loadingAdmin.value = true
  try {
    admin.value = await dashboardApi.admin()
  } catch (e) {
    ElMessage.error('管理员仪表盘加载失败')
  } finally {
    loadingAdmin.value = false
  }
}

function loadAll() {
  loadPersonal()
  loadAdmin()
}

loadAll()
</script>

<style lang="scss" scoped>
.dashboard {
  .page-header {
    .header-meta {
      display: flex;
      align-items: center;
      gap: 12px;
      .welcome {
        color: #606266;
        font-size: 14px;
      }
    }
  }
}

.section-block {
  margin-bottom: 8px;
}

.section-title {
  font-size: 15px;
  font-weight: 600;
  color: #1d2129;
  margin: 4px 0 12px;
  padding-left: 10px;
  border-left: 3px solid #409eff;
}

.row-mb {
  margin-bottom: 16px;
}

/* 个人指标小卡片 */
.info-card {
  background: #fff;
  border: 1px solid #ebeef5;
  border-radius: 10px;
  padding: 18px 20px;
  margin-bottom: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  transition: transform 0.25s ease, box-shadow 0.25s ease;
  height: calc(100% - 16px);
  min-height: 110px;
  display: flex;
  flex-direction: column;
  justify-content: center;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08);
  }

  &__label {
    font-size: 13px;
    color: #909399;
    margin-bottom: 8px;
  }

  &__value {
    font-size: 26px;
    font-weight: 700;
    line-height: 1.2;
    color: #1d2129;

    .placeholder { color: #c0c4cc; }
  }

  &__desc {
    font-size: 12px;
    color: #c0c4cc;
    margin-top: 6px;
  }

  &--week {
    .info-card__value { font-size: 18px; }
    border-left: 4px solid #409eff;
  }
  &--blue { border-left: 4px solid #409eff; .info-card__value { color: #409eff; } }
  &--orange { border-left: 4px solid #e6a23c; .info-card__value { color: #e6a23c; } }
  &--green { border-left: 4px solid #67c23a; .info-card__value { color: #67c23a; } }
  &--purple { border-left: 4px solid #8b5cf6; .info-card__value { color: #8b5cf6; } }
  &--gray { border-left: 4px solid #909399; .info-card__value { color: #606266; } }
}

.chart-card {
  margin-bottom: 0;
  min-height: 300px;
}

.recent-card {
  margin-bottom: 0;
  max-height: 320px;
  overflow-y: auto;

  .log-line {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    color: #303133;

    .log-resource {
      color: #606266;
      font-weight: 500;
    }
    .log-detail {
      color: #909399;
      font-size: 12px;
    }
  }
}

.admin-metric-card {
  margin-bottom: 0;
  height: 100%;

  .metric-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }

  .metric-main { flex: 1; min-width: 0; }

  .metric-num {
    font-size: 36px;
    font-weight: 700;
    line-height: 1.1;
    color: #409eff;

    small {
      font-size: 16px;
      font-weight: 500;
      margin-left: 4px;
      color: #909399;
    }
  }

  .metric-num--orange { color: #e6a23c; }
  .metric-num--red { color: #f56c6c; }

  .metric-sub {
    margin-top: 6px;
    font-size: 12px;
    color: #909399;
  }
}

.title-sub {
  font-size: 12px;
  color: #909399;
  font-weight: normal;
  margin-left: 6px;
}

/* 卡片配置面板 */
.card-config {
  &__title {
    font-size: 13px;
    font-weight: 600;
    color: #303133;
    margin: 0 0 8px;
    padding-bottom: 6px;
    border-bottom: 1px solid #ebeef5;

    &:not(:first-child) {
      margin-top: 12px;
    }
  }

  &__item {
    display: block;
    margin: 0 0 4px !important;
    height: 28px;
    line-height: 28px;
  }

  &__footer {
    margin-top: 12px;
    padding-top: 8px;
    border-top: 1px solid #ebeef5;
    text-align: right;
  }
}

/* 响应式 */
@media (max-width: 1200px) {
  .chart-card { min-height: 280px; }
}

@media (max-width: 768px) {
  .dashboard {
    .page-header {
      flex-direction: column;
      align-items: flex-start;
      gap: 8px;
      .header-meta { width: 100%; flex-wrap: wrap; }
    }
  }
  .info-card { min-height: 96px; padding: 14px 16px; }
  .info-card__value { font-size: 22px; }
  .admin-metric-card .metric-num { font-size: 28px; }
}
</style>
