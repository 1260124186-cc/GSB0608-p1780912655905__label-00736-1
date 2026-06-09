<template>
  <div class="login-wrapper">
    <div class="login-card">
      <div class="login-header">
        <el-icon :size="36" color="#409eff"><DataAnalysis /></el-icon>
        <h2>每周工作量统计系统</h2>
        <p class="login-subtitle">Weekly Workload Statistics</p>
      </div>

      <!-- 登录表单 -->
      <el-form v-if="!isRegister" ref="loginFormRef" :model="loginForm" :rules="loginRules" label-width="0" size="large">
        <el-form-item prop="username">
          <el-input v-model="loginForm.username" placeholder="请输入用户名" prefix-icon="User" />
        </el-form-item>
        <el-form-item prop="password">
          <el-input v-model="loginForm.password" type="password" placeholder="请输入密码"
            prefix-icon="Lock" show-password @keyup.enter="handleLogin" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loginLoading" style="width: 100%" @click="handleLogin">
            登 录
          </el-button>
        </el-form-item>
        <div class="form-switch">
          <el-button link type="primary" @click="switchToRegister">没有账号？立即注册</el-button>
        </div>
      </el-form>

      <!-- 注册表单 -->
      <el-form v-else ref="regFormRef" :model="regForm" :rules="regRules" label-width="0" size="large">
        <el-form-item prop="username">
          <el-input v-model="regForm.username" placeholder="用户名（3-50个字符）" prefix-icon="User" />
        </el-form-item>
        <el-form-item prop="password">
          <el-input v-model="regForm.password" type="password" placeholder="密码（至少6位）"
            prefix-icon="Lock" show-password />
        </el-form-item>
        <el-form-item prop="real_name">
          <el-input v-model="regForm.real_name" placeholder="真实姓名" prefix-icon="UserFilled" />
        </el-form-item>
        <el-form-item prop="team">
          <el-input v-model="regForm.team" placeholder="所属团队（可选）" prefix-icon="OfficeBuilding" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="regLoading" style="width: 100%" @click="handleRegister">
            注 册
          </el-button>
        </el-form-item>
        <div class="form-switch">
          <el-button link type="primary" @click="switchToLogin">已有账号？返回登录</el-button>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { authApi } from '@/api'

const router = useRouter()
const userStore = useUserStore()
const isRegister = ref(false)

// 登录
const loginFormRef = ref(null)
const loginLoading = ref(false)
const loginForm = reactive({ username: '', password: '' })
const loginRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

async function handleLogin() {
  const valid = await loginFormRef.value.validate().catch(() => false)
  if (!valid) return
  loginLoading.value = true
  try {
    await userStore.login(loginForm.username, loginForm.password)
    ElMessage.success('登录成功')
    router.push('/')
  } catch (err) {
    // 直接显示接口返回的错误消息
    const msg = err.response?.data?.message || err.response?.data?.detail || '登录失败'
    ElMessage.error(msg)
  } finally {
    loginLoading.value = false
  }
}

// 注册
const regFormRef = ref(null)
const regLoading = ref(false)
const regForm = reactive({ username: '', password: '', real_name: '', team: '' })
const regRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '3-50个字符', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '至少6位', trigger: 'blur' }],
  real_name: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }],
}

async function handleRegister() {
  const valid = await regFormRef.value.validate().catch(() => false)
  if (!valid) return
  regLoading.value = true
  try {
    await authApi.register(regForm)
    ElMessage.success('注册成功，请登录')
    switchToLogin()
  } catch (err) {
    // 直接显示接口返回的错误消息
    const msg = err.response?.data?.message || err.response?.data?.detail || '注册失败'
    ElMessage.error(msg)
  } finally {
    regLoading.value = false
  }
}

// 切换
function switchToRegister() {
  isRegister.value = true
  nextTick(() => regFormRef.value?.clearValidate())
}

function switchToLogin() {
  isRegister.value = false
  nextTick(() => loginFormRef.value?.clearValidate())
}
</script>

<style lang="scss" scoped>
.login-wrapper {
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #e8edf5 0%, #d5dce8 50%, #c3cfe2 100%);
}

.login-card {
  width: 400px;
  background: #fff;
  border-radius: 12px;
  padding: 40px 36px 32px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

.login-header {
  text-align: center;
  margin-bottom: 32px;

  h2 {
    margin-top: 12px;
    font-size: 22px;
    color: #303133;
  }

  .login-subtitle {
    margin-top: 4px;
    font-size: 13px;
    color: #909399;
  }
}

.form-switch {
  text-align: center;
}

/* 修复浏览器自动填充时输入框背景色问题 */
:deep(.el-input__wrapper) {
  &:has(input:-webkit-autofill) {
    background-color: #fff !important;
  }
}

:deep(input:-webkit-autofill),
:deep(input:-webkit-autofill:hover),
:deep(input:-webkit-autofill:focus),
:deep(input:-webkit-autofill:active) {
  -webkit-box-shadow: 0 0 0 30px white inset !important;
  -webkit-text-fill-color: #606266 !important;
  transition: background-color 5000s ease-in-out 0s;
}
</style>
