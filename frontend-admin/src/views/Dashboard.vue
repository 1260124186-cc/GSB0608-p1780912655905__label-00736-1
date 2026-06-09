<template>
  <div class="page-container dashboard-page">
    <div class="page-header">
      <span class="page-title">系统首页</span>
      <div class="page-header__actions">
        <el-button icon="Setting" @click="openConfigDrawer">卡片配置</el-button>
        <el-button icon="Refresh" @click="loadAll" :loading="loading">刷新</el-button>
      </div>
    </div>

    <div v-loading="loading">
      <el-row v-for="(row, ri) in cardRows" :key="ri" :gutter="16" class="dashboard-row">
        <el-col
          v-for="card in row"
          :key="card.key"
          :xs="24"
          :sm="card.spanSm"
          :md="card.spanMd"
          :lg="card.spanLg"
        >
          <!-- 本周周报状态 -->
          <div v-if="card.key === 'report_status'" class="dash-card dash-card--status" :class="statusCardClass">
            <div class="dash-card__header">
              <el-icon :size="20"><Document /></el-icon>
              <span>本周周报状态</span>
            </div>
            <div class="dash-card__body">
              <div class="status-badge">{{ personalData.report_status?.status || '--' }}</div>
              <div class="status-week">
                {{ personalData.report_status?.year }}年 第{{ personalData.report_status?.week_number }}周
              </div>
            </div>
          </div>

          <!-- 本年度累计核心指标 -->
          <div v-else-if="card.key === 'yearly_metrics'" class="dash-card">
            <div class="dash-card__header">
              <el-icon :size="20"><DataLine /></el-icon>
              <span>本年度累计核心指标</span>
              <span class="dash-card__year">{{ personalData.yearly_metrics?.year }}年</span>
            </div>
            <div class="dash-card__body metrics-grid">
              <div class="metric-item">
                <div class="metric-value blue">{{ personalData.yearly_metrics?.jira_closed ?? 0 }}</div>
                <div class="metric-label">JIRA关闭</div>
              </div>
              <div class="metric-item">
                <div class="metric-value orange">{{ personalData.yearly_metrics?.jira_new_issue ?? 0 }}</div>
                <div class="metric-label">新增问题</div>
              </div>
              <div class="metric-item">
                <div class="metric-value green">{{ personalData.yearly_metrics?.acc_case_written ?? 0 }}</div>
                <div class="metric-label">验收用例</div>
              </div>
              <div class="metric-item">
                <div class="metric-value red">{{ personalData.yearly_metrics?.acc_issue_found ?? 0 }}</div>
                <div class="metric-label">发现问题</div>
              </div>
              <div class="metric-item">
                <div class="metric-value purple">{{ personalData.yearly_metrics?.report_write ?? 0 }}</div>
                <div class="metric-label">报告编写</div>
              </div>
              <div class="metric-item">
                <div class="metric-value cyan">{{ personalData.yearly_metrics?.jira_transferred ?? 0 }}</div>
                <div class="metric-label">转现场</div>
              </div>
            </div>
          </div>

          <!-- 近8周 JIRA 关闭数 -->
          <div v-else-if="card.key === 'jira_trend'" class="dash-card">
            <div class="dash-card__header">
              <el-icon :size="20"><TrendCharts /></el-icon>
              <span>近8周 JIRA 关闭数</span>
            </div>
            <div class="dash-card__body chart-body">
              <v-chart :option="jiraTrendOption" style="height: 240px" autoresize />
            </div>
          </div>

          <!-- 最近操作动态 -->
          <div v-else-if="card.key === 'recent_operations'" class="dash-card">
            <div class="dash-card__header">
              <el-icon :size="20"><Clock /></el-icon>
              <span>最近操作动态</span>
            </div>
            <div class="dash-card__body">
              <div v-if="personalData.recent_operations?.length === 0" class="empty-hint">暂无操作记录</div>
              <div v-else class="op-list">
                <div
                  v-for="op in personalData.recent_operations"
                  :key="op.id"
                  class="op-item"
                >
                  <div class="op-dot" :class="getOpDotClass(op.action)"></div>
                  <div class="op-content">
                    <div class="op-text">
                      <el-tag size="small" :type="getActionTagType(op.action)" effect="plain">{{ op.action }}</el-tag>
                      <span class="op-resource">{{ op.resource }}</span>
                    </div>
                    <div class="op-time">{{ formatTime(op.created_at) }}</div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 管理员：全团队本周提交率 -->
          <div v-else-if="card.key === 'submission_rate' && userStore.isAdmin && adminData" class="dash-card dash-card--rate">
            <div class="dash-card__header">
              <el-icon :size="20"><Finished /></el-icon>
              <span>全团队本周提交率</span>
            </div>
            <div class="dash-card__body rate-body">
              <div class="rate-circle">
                <v-chart :option="rateGaugeOption" style="height: 180px" autoresize />
              </div>
              <div class="rate-detail">
                已提交 <strong>{{ adminData.submission_rate?.submitted_count }}</strong> / {{ adminData.submission_rate?.total_count }} 人
              </div>
            </div>
          </div>

          <!-- 管理员：待审批数量 -->
          <div v-else-if="card.key === 'pending_approvals' && userStore.isAdmin && adminData" class="dash-card dash-card--pending">
            <div class="dash-card__header">
              <el-icon :size="20"><Bell /></el-icon>
              <span>待审批数量</span>
            </div>
            <div class="dash-card__body center-body">
              <div class="big-number orange">{{ adminData.pending_approvals ?? 0 }}</div>
              <div class="big-label">条待审批周报</div>
            </div>
          </div>

          <!-- 管理员：逾期未提交人员 -->
          <div v-else-if="card.key === 'overdue_users' && userStore.isAdmin && adminData" class="dash-card dash-card--overdue">
            <div class="dash-card__header">
              <el-icon :size="20"><WarningFilled /></el-icon>
              <span>逾期未提交人员</span>
            </div>
            <div class="dash-card__body center-body">
              <div class="big-number red">{{ adminData.overdue_users?.length ?? 0 }}</div>
              <div class="big-label">人未提交</div>
            </div>
          </div>

          <!-- 管理员：各团队提交进度 -->
          <div v-else-if="card.key === 'team_progress' && userStore.isAdmin && adminData" class="dash-card">
            <div class="dash-card__header">
              <el-icon :size="20"><Histogram /></el-icon>
              <span>各团队提交进度</span>
            </div>
            <div class="dash-card__body chart-body">
              <v-chart :option="teamProgressOption" style="height: 280px" autoresize />
            </div>
          </div>

          <!-- 管理员：逾期未提交人员名单 -->
          <div v-else-if="card.key === 'overdue_list' && userStore.isAdmin && adminData" class="dash-card">
            <div class="dash-card__header">
              <el-icon :size="20"><UserFilled /></el-icon>
              <span>逾期未提交人员名单</span>
            </div>
            <div class="dash-card__body">
              <div v-if="adminData.overdue_users?.length === 0" class="empty-hint">本周全员已提交，无逾期人员</div>
              <el-table v-else :data="adminData.overdue_users" size="small" stripe max-height="260">
                <el-table-column prop="real_name" label="姓名" min-width="80" />
                <el-table-column prop="team" label="团队" min-width="100" />
                <el-table-column prop="status" label="状态" min-width="80">
                  <template #default="{ row }">
                    <el-tag size="small" :type="row.status === '未填写' ? 'danger' : 'warning'">{{ row.status }}</el-tag>
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </div>

          <!-- 管理员：近30天团队工作量趋势 -->
          <div v-else-if="card.key === 'workload_trend' && userStore.isAdmin && adminData" class="dash-card">
            <div class="dash-card__header">
              <el-icon :size="20"><TrendCharts /></el-icon>
              <span>近30天团队工作量趋势</span>
            </div>
            <div class="dash-card__body chart-body">
              <v-chart :option="workloadTrendOption" style="height: 300px" autoresize />
            </div>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 卡片配置抽屉 -->
    <el-drawer v-model="showConfigDrawer" title="卡片配置" size="360px" :destroy-on-close="false">
      <div class="config-tip">拖拽调整卡片顺序，开关控制卡片显隐</div>
      <div class="config-list">
        <div
          v-for="(card, idx) in configCards"
          :key="card.key"
          class="config-item"
          draggable="true"
          @dragstart="onDragStart(idx, $event)"
          @dragover.prevent="onDragOver(idx)"
          @drop="onDrop(idx)"
        >
          <el-icon class="drag-handle"><Rank /></el-icon>
          <span class="config-label">{{ card.label }}</span>
          <el-switch v-model="card.visible" size="small" />
        </div>
      </div>
      <template #footer>
        <el-button @click="showConfigDrawer = false">取消</el-button>
        <el-button type="primary" @click="saveConfig" :loading="configSaving">保存</el-button>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { dashboardApi } from '@/api'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const userStore = useUserStore()
const loading = ref(false)
const personalData = ref({})
const adminData = ref(null)

const cardConfig = ref([])
const showConfigDrawer = ref(false)
const configSaving = ref(false)
const configCards = ref([])
const dragIdx = ref(null)

const CARD_LAYOUT = {
  report_status:    { spanSm: 12, spanMd: 8,  spanLg: 6,  rowSpan: 6 },
  yearly_metrics:   { spanSm: 12, spanMd: 16, spanLg: 18, rowSpan: 18 },
  jira_trend:       { spanSm: 24, spanMd: 14, spanLg: 14, rowSpan: 14 },
  recent_operations:{ spanSm: 24, spanMd: 10, spanLg: 10, rowSpan: 10 },
  submission_rate:  { spanSm: 8,  spanMd: 8,  spanLg: 8,  rowSpan: 8 },
  pending_approvals:{ spanSm: 8,  spanMd: 8,  spanLg: 8,  rowSpan: 8 },
  overdue_users:    { spanSm: 8,  spanMd: 8,  spanLg: 8,  rowSpan: 8 },
  team_progress:    { spanSm: 24, spanMd: 14, spanLg: 14, rowSpan: 14 },
  overdue_list:     { spanSm: 24, spanMd: 10, spanLg: 10, rowSpan: 10 },
  workload_trend:   { spanSm: 24, spanMd: 24, spanLg: 24, rowSpan: 24 },
}

const visibleCards = computed(() => cardConfig.value.filter(c => c.visible))

const cardRows = computed(() => {
  const rows = []
  let currentRow = []
  let currentSpan = 0

  for (const card of visibleCards.value) {
    const layout = CARD_LAYOUT[card.key]
    if (!layout) continue
    const span = layout.rowSpan
    if (currentSpan + span > 24 && currentRow.length > 0) {
      rows.push(currentRow)
      currentRow = []
      currentSpan = 0
    }
    currentRow.push({ ...card, spanSm: layout.spanSm, spanMd: layout.spanMd, spanLg: layout.spanLg })
    currentSpan += span
  }
  if (currentRow.length > 0) {
    rows.push(currentRow)
  }
  return rows
})

const statusCardClass = computed(() => {
  const s = personalData.value.report_status?.status
  if (s === '未填写') return 'status-none'
  if (s === '草稿') return 'status-draft'
  if (s === '已提交') return 'status-submitted'
  if (s === '已通过') return 'status-approved'
  return 'status-none'
})

const jiraTrendOption = computed(() => {
  const trend = personalData.value.jira_trend || []
  return {
    tooltip: { trigger: 'axis' },
    grid: { top: 20, bottom: 30, left: 10, right: 20, containLabel: true },
    xAxis: {
      type: 'category',
      data: trend.map(t => t.label),
      axisLabel: { fontSize: 11 },
      boundaryGap: false,
    },
    yAxis: { type: 'value', minInterval: 1, splitLine: { lineStyle: { type: 'dashed' } } },
    series: [{
      type: 'line',
      data: trend.map(t => t.closed_count),
      smooth: true,
      symbol: 'circle',
      symbolSize: 6,
      lineStyle: { width: 2, color: '#409eff' },
      itemStyle: { color: '#409eff' },
      areaStyle: {
        color: {
          type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(64,158,255,0.3)' },
            { offset: 1, color: 'rgba(64,158,255,0.02)' },
          ],
        },
      },
    }],
  }
})

const rateGaugeOption = computed(() => {
  const rate = adminData.value?.submission_rate?.rate ?? 0
  return {
    series: [{
      type: 'gauge',
      startAngle: 200,
      endAngle: -20,
      min: 0,
      max: 100,
      progress: { show: true, width: 14, itemStyle: { color: '#409eff' } },
      axisLine: { lineStyle: { width: 14, color: [[1, '#ebeef5']] } },
      axisTick: { show: false },
      splitLine: { show: false },
      axisLabel: { show: false },
      pointer: { show: false },
      title: { show: false },
      detail: {
        valueAnimation: true,
        fontSize: 28,
        fontWeight: 700,
        color: '#409eff',
        offsetCenter: [0, '0%'],
        formatter: '{value}%',
      },
      data: [{ value: rate }],
    }],
  }
})

const teamProgressOption = computed(() => {
  const teams = adminData.value?.team_progress || []
  const sorted = [...teams].sort((a, b) => a.rate - b.rate)
  return {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter(params) {
        const d = params[0]
        const item = sorted[d.dataIndex]
        return `${item.team}<br/>提交率: ${item.rate}%<br/>已提交: ${item.submitted}/${item.total}`
      },
    },
    grid: { top: 10, bottom: 10, left: 10, right: 50, containLabel: true },
    xAxis: { type: 'value', max: 100, axisLabel: { formatter: '{value}%' }, splitLine: { lineStyle: { type: 'dashed' } } },
    yAxis: { type: 'category', data: sorted.map(t => t.team), axisLabel: { fontSize: 12 } },
    series: [{
      type: 'bar',
      data: sorted.map(t => ({
        value: t.rate,
        itemStyle: {
          color: t.rate >= 80 ? '#67c23a' : t.rate >= 50 ? '#e6a23c' : '#f56c6c',
          borderRadius: [0, 4, 4, 0],
        },
      })),
      barMaxWidth: 20,
      label: { show: true, position: 'right', formatter: '{c}%', fontSize: 12 },
    }],
  }
})

const workloadTrendOption = computed(() => {
  const trend = adminData.value?.workload_trend || []
  return {
    tooltip: { trigger: 'axis' },
    grid: { top: 30, bottom: 40, left: 10, right: 20, containLabel: true },
    xAxis: {
      type: 'category',
      data: trend.map(t => t.date),
      axisLabel: { rotate: 30, fontSize: 11, formatter(val) { return dayjs(val).format('MM-DD') } },
      boundaryGap: false,
    },
    yAxis: { type: 'value', minInterval: 1, splitLine: { lineStyle: { type: 'dashed' } } },
    series: [{
      type: 'line',
      data: trend.map(t => t.count),
      smooth: true,
      symbol: 'circle',
      symbolSize: 6,
      lineStyle: { width: 2, color: '#8b5cf6' },
      itemStyle: { color: '#8b5cf6' },
      areaStyle: {
        color: {
          type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(139,92,246,0.3)' },
            { offset: 1, color: 'rgba(139,92,246,0.02)' },
          ],
        },
      },
    }],
  }
})

function getOpDotClass(action) {
  const map = { CREATE: 'dot-green', UPDATE: 'dot-blue', DELETE: 'dot-red', LOGIN: 'dot-gray' }
  return map[action] || 'dot-gray'
}

function getActionTagType(action) {
  const map = { CREATE: 'success', UPDATE: '', DELETE: 'danger', LOGIN: 'info' }
  return map[action] || 'info'
}

function formatTime(t) {
  if (!t) return ''
  return dayjs(t).format('MM-DD HH:mm')
}

function onDragStart(idx) {
  dragIdx.value = idx
}

function onDragOver(idx) {
  if (dragIdx.value === null || dragIdx.value === idx) return
  const list = [...configCards.value]
  const item = list.splice(dragIdx.value, 1)[0]
  list.splice(idx, 0, item)
  configCards.value = list
  dragIdx.value = idx
}

function onDrop() {
  dragIdx.value = null
}

async function saveConfig() {
  configSaving.value = true
  try {
    const cards = configCards.value.map((c, idx) => ({
      key: c.key,
      visible: c.visible,
      sort_order: idx,
    }))
    await dashboardApi.saveCardConfig({ cards })
    cardConfig.value = configCards.value.map((c, idx) => ({
      key: c.key,
      label: c.label,
      visible: c.visible,
      sort_order: idx,
    }))
    ElMessage.success('卡片配置已保存')
    showConfigDrawer.value = false
  } catch {
    ElMessage.error('保存失败')
  } finally {
    configSaving.value = false
  }
}

async function loadAll() {
  loading.value = true
  try {
    const [pRes, cfgRes] = await Promise.all([
      dashboardApi.personal(),
      dashboardApi.getCardConfig(),
    ])
    personalData.value = pRes
    cardConfig.value = cfgRes

    if (userStore.isAdmin) {
      const aRes = await dashboardApi.admin()
      adminData.value = aRes
    }
  } finally {
    loading.value = false
  }
}

function openConfigDrawer() {
  configCards.value = cardConfig.value.map(c => ({ ...c }))
  showConfigDrawer.value = true
}

onMounted(loadAll)
</script>

<style lang="scss" scoped>
.dashboard-page {
  padding: 24px;
}

.page-header__actions {
  display: flex;
  gap: 8px;
}

.dashboard-row {
  margin-bottom: 16px;
}

.dash-card {
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  border: 1px solid #ebeef5;
  padding: 20px;
  height: 100%;
  transition: transform 0.25s ease, box-shadow 0.25s ease;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);
  }

  &__header {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 15px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 1px solid #f0f2f5;
  }

  &__year {
    margin-left: auto;
    font-size: 12px;
    font-weight: 400;
    color: #909399;
  }

  &__body {
    min-height: 60px;
  }
}

.status-badge {
  font-size: 32px;
  font-weight: 700;
  text-align: center;
  padding: 12px 0 8px;
}

.status-week {
  text-align: center;
  font-size: 13px;
  color: #909399;
}

.status-none .status-badge { color: #f56c6c; }
.status-draft .status-badge { color: #e6a23c; }
.status-submitted .status-badge { color: #409eff; }
.status-approved .status-badge { color: #67c23a; }

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 12px;
  text-align: center;
}

.metric-item {
  padding: 8px 4px;
  border-radius: 8px;
  background: #f8f9fb;
  transition: background 0.2s;

  &:hover {
    background: #f0f2f5;
  }
}

.metric-value {
  font-size: 24px;
  font-weight: 700;
  line-height: 1.3;

  &.blue { color: #409eff; }
  &.orange { color: #e6a23c; }
  &.green { color: #67c23a; }
  &.red { color: #f56c6c; }
  &.purple { color: #8b5cf6; }
  &.cyan { color: #0891b2; }
}

.metric-label {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.chart-body {
  min-height: 240px;
}

.op-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.op-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}

.op-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-top: 6px;
  flex-shrink: 0;

  &.dot-green { background: #67c23a; }
  &.dot-blue { background: #409eff; }
  &.dot-red { background: #f56c6c; }
  &.dot-gray { background: #c0c4cc; }
}

.op-content {
  flex: 1;
  min-width: 0;
}

.op-text {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.op-resource {
  font-size: 13px;
  color: #606266;
}

.op-time {
  font-size: 12px;
  color: #c0c4cc;
  margin-top: 2px;
}

.rate-body {
  text-align: center;
}

.rate-detail {
  font-size: 14px;
  color: #606266;
  margin-top: 4px;

  strong {
    color: #409eff;
    font-size: 16px;
  }
}

.center-body {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 24px 0;
}

.big-number {
  font-size: 48px;
  font-weight: 700;
  line-height: 1.2;

  &.orange { color: #e6a23c; }
  &.red { color: #f56c6c; }
}

.big-label {
  font-size: 14px;
  color: #909399;
  margin-top: 8px;
}

.empty-hint {
  text-align: center;
  color: #c0c4cc;
  padding: 32px 0;
  font-size: 14px;
}

.config-tip {
  font-size: 13px;
  color: #909399;
  margin-bottom: 16px;
}

.config-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.config-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  background: #f8f9fb;
  border-radius: 8px;
  cursor: grab;
  transition: background 0.2s, box-shadow 0.2s;

  &:active {
    cursor: grabbing;
  }

  &:hover {
    background: #f0f2f5;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  }
}

.drag-handle {
  font-size: 16px;
  color: #c0c4cc;
  cursor: grab;
}

.config-label {
  flex: 1;
  font-size: 14px;
  color: #303133;
}

@media (max-width: 1200px) {
  .metrics-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .dashboard-page {
    padding: 12px;
  }

  .metrics-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
