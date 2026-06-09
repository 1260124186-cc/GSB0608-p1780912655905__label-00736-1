<template>
  <div class="page-container">
    <div class="page-header">
      <span class="page-title">用户管理</span>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-input v-model="keyword" placeholder="搜索用户名/姓名" prefix-icon="Search"
        clearable style="width: 220px" @clear="loadUsers" @keyup.enter="loadUsers" />
      <el-input v-model="filterTeam" placeholder="团队筛选" clearable style="width: 160px"
        @clear="loadUsers" @keyup.enter="loadUsers" />
      <el-button type="primary" icon="Search" @click="loadUsers">搜索</el-button>
    </div>

    <div class="card">
      <el-table :data="users" v-loading="loading" stripe border style="width: 100%">
        <el-table-column prop="id" label="ID" width="70" align="center" />
        <el-table-column prop="username" label="用户名" min-width="120" />
        <el-table-column prop="real_name" label="真实姓名" min-width="100" />
        <el-table-column label="团队" min-width="120">
          <template #default="{ row }">{{ row.team || '-' }}</template>
        </el-table-column>
        <el-table-column label="角色" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.role === 'admin' ? 'danger' : ''">
              {{ row.role === 'admin' ? '管理员' : '普通用户' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'info'">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" min-width="160" />
        <el-table-column label="操作" width="160" align="center" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" icon="Edit" @click="openEdit(row)">编辑</el-button>
            <template v-if="row.role !== 'admin'">
              <el-popconfirm :title="`确定${row.is_active ? '禁用' : '启用'}该用户？`"
                @confirm="handleToggle(row.id)">
                <template #reference>
                  <el-button link :type="row.is_active ? 'warning' : 'success'">
                    {{ row.is_active ? '禁用' : '启用' }}
                  </el-button>
                </template>
              </el-popconfirm>
            </template>
          </template>
        </el-table-column>
      </el-table>
      <div style="display: flex; justify-content: flex-end; margin-top: 16px">
        <el-pagination v-model:current-page="page" v-model:page-size="pageSize"
          :total="total" :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next"
          @size-change="loadUsers" @current-change="loadUsers" />
      </div>
    </div>

    <!-- 编辑弹窗 -->
    <el-dialog v-model="editVisible" title="编辑用户" width="420px" :close-on-click-modal="false"
      @closed="editFormRef?.resetFields()">
      <el-form ref="editFormRef" :model="editForm" :rules="editRules" label-width="80px">
        <el-form-item label="用户名">
          <el-input :model-value="editForm.username" disabled />
        </el-form-item>
        <el-form-item label="真实姓名" prop="real_name">
          <el-input v-model="editForm.real_name" />
        </el-form-item>
        <el-form-item label="团队" prop="team">
          <el-input v-model="editForm.team" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="editForm.role" style="width: 100%">
            <el-option label="普通用户" value="user" />
            <el-option label="管理员" value="admin" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="editLoading" @click="handleEdit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { userApi } from '@/api'

const users = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const keyword = ref('')
const filterTeam = ref('')

async function loadUsers() {
  loading.value = true
  try {
    const params = { page: page.value, size: pageSize.value }
    if (keyword.value) params.keyword = keyword.value
    if (filterTeam.value) params.team = filterTeam.value
    const res = await userApi.getList(params)
    users.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}

async function handleToggle(id) {
  await userApi.toggleStatus(id)
  ElMessage.success('操作成功')
  loadUsers()
}

// 编辑
const editVisible = ref(false)
const editFormRef = ref(null)
const editLoading = ref(false)
const editId = ref(null)
const editForm = reactive({ username: '', real_name: '', team: '', role: 'user' })
const editRules = {
  real_name: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }],
}

function openEdit(row) {
  editId.value = row.id
  editForm.username = row.username
  editForm.real_name = row.real_name
  editForm.team = row.team || ''
  editForm.role = row.role
  editVisible.value = true
}

async function handleEdit() {
  const valid = await editFormRef.value.validate().catch(() => false)
  if (!valid) return
  editLoading.value = true
  try {
    await userApi.update(editId.value, {
      real_name: editForm.real_name,
      team: editForm.team,
      role: editForm.role,
    })
    ElMessage.success('更新成功')
    editVisible.value = false
    loadUsers()
  } finally {
    editLoading.value = false
  }
}

loadUsers()
</script>
