<template>
  <div class="schedule-check-view">
    <h2 class="page-title">🗓️ 排期检查器</h2>
    <p class="page-desc">填入影城编码、Token 与日期范围，检查指定影城是否存在排期信息。</p>

    <!-- 表单区 -->
    <el-card class="form-card" shadow="never">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px" label-position="right">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="Token" prop="token">
              <el-input
                v-model="form.token"
                type="password"
                show-password
                placeholder="请输入 API Token"
                clearable
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="影城编码" prop="theatre_code">
              <el-input
                v-model="form.theatre_code"
                placeholder="请输入影城编码, 如 1001"
                clearable
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="开始日期" prop="begin_date">
              <el-date-picker
                v-model="form.begin_date"
                type="date"
                value-format="YYYY-MM-DD"
                placeholder="选择开始日期"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="结束日期" prop="end_date">
              <el-date-picker
                v-model="form.end_date"
                type="date"
                value-format="YYYY-MM-DD"
                placeholder="选择结束日期"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleCheck">
            🗓️ 检查排期
          </el-button>
          <el-button @click="handleReset">重置</el-button>
          <span v-if="loading" class="loading-tip">请求中, 请稍候...</span>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 结果区 -->
    <el-card v-if="hasQueried" class="result-card" shadow="never">
      <template v-if="errorMsg">
        <el-alert type="error" :closable="false" class="result-alert">
          <template #title>
            <b>请求失败</b>: {{ errorMsg }}
          </template>
        </el-alert>
        <el-collapse class="raw-collapse">
          <el-collapse-item title="查看接口原始返回">
            <pre class="raw-response">{{ rawResponse || '(空)' }}</pre>
          </el-collapse-item>
        </el-collapse>
      </template>

      <template v-else-if="schedules.length === 0">
        <el-alert type="warning" :closable="false" class="result-alert">
          <template #title>
            <b>无排期</b>：指定影城在所选日期范围内没有排期记录。
          </template>
        </el-alert>
        <el-collapse class="raw-collapse">
          <el-collapse-item title="查看接口原始返回">
            <pre class="raw-response">{{ rawResponse || '(空)' }}</pre>
          </el-collapse-item>
        </el-collapse>
      </template>

      <template v-else>
        <div class="result-header">
          <el-alert type="success" :closable="false" show-icon class="result-alert">
            <template #title>
              共找到 <b>{{ schedules.length }}</b> 条排期记录
            </template>
          </el-alert>
        </div>

        <el-table
          :data="schedules"
          stripe
          border
          style="width: 100%; margin-top: 12px"
          empty-text="无数据"
        >
          <el-table-column type="index" label="#" width="50" />
          <el-table-column
            v-for="col in dynamicColumns"
            :key="col"
            :prop="col"
            :label="columnLabelMap[col] || col"
            min-width="120"
            show-overflow-tooltip
          />
        </el-table>

        <el-collapse class="raw-collapse">
          <el-collapse-item title="查看接口原始返回">
            <pre class="raw-response">{{ rawResponse || '(空)' }}</pre>
          </el-collapse-item>
        </el-collapse>
      </template>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import axios from 'axios'

const API_BASE = '/api/v1/schedule'

// ----- 表单 -----
const formRef = ref<FormInstance | null>(null)
const loading = ref(false)

const form = reactive({
  token: '',
  theatre_code: '',
  begin_date: '',
  end_date: ''
})

const rules: FormRules = {
  token: [{ required: true, message: '请输入 Token', trigger: 'blur' }],
  theatre_code: [{ required: true, message: '请输入影城编码', trigger: 'blur' }],
  begin_date: [{ required: true, message: '请选择开始日期', trigger: 'change' }],
  end_date: [{ required: true, message: '请选择结束日期', trigger: 'change' }]
}

// ----- 结果 -----
const hasQueried = ref(false)
const errorMsg = ref('')
const rawResponse = ref('')
const schedules = ref<Record<string, any>[]>([])

// 把接口常见英文键名映射成友好的中文表头
const columnLabelMap: Record<string, string> = {
  sessionid: '场次ID',
  session_id: '场次ID',
  id: 'ID',
  begintime: '开场时间',
  begin_time: '开场时间',
  starttime: '开始时间',
  start_time: '开始时间',
  endtime: '结束时间',
  end_time: '结束时间',
  hallname: '影厅',
  hall_name: '影厅',
  screen: '影厅',
  room: '影厅',
  moviename: '影片名称',
  movie_name: '影片名称',
  filmname: '影片名称',
  film_name: '影片名称',
  film: '影片名称',
  movielength: '片长',
  movie_length: '片长',
  language: '语种',
  format: '制式',
  seatcount: '座位数',
  seat_count: '座位数',
  price: '票价',
  status: '状态',
  theatrecode: '影城编码',
  theatre_code: '影城编码',
  theatrename: '影城名称',
  theatre_name: '影城名称',
  date: '日期',
  showdate: '放映日期',
  auditorium: '影厅',
  seatssold: '已售票数',
  attribute: '制式',
  film_code: '影片编码',
  film_title: '影片名称',
  showtime: '开场时间'
}

const dynamicColumns = computed(() => {
  const cols = new Set<string>()
  for (const row of schedules.value) {
    Object.keys(row).forEach(k => cols.add(k))
  }
  return Array.from(cols)
})

// ----- 事件 -----
function handleCheck() {
  formRef.value?.validate(async (valid) => {
    if (!valid) return

    if (form.begin_date > form.end_date) {
      ElMessage.warning('开始日期不能晚于结束日期')
      return
    }

    loading.value = true
    hasQueried.value = true
    errorMsg.value = ''
    rawResponse.value = ''
    schedules.value = []

    try {
      const resp = await axios.post(`${API_BASE}/check`, { ...form })
      const data = resp.data

      rawResponse.value = data.raw_response || ''

      if (!data.success) {
        errorMsg.value = data.error || '未知错误'
        return
      }

      schedules.value = Array.isArray(data.schedules) ? data.schedules : []
    } catch (err: any) {
      const msg = err?.response?.data?.detail || err?.response?.data?.error || err?.message || '请求异常'
      errorMsg.value = String(msg)
    } finally {
      loading.value = false
    }
  })
}

function handleReset() {
  formRef.value?.resetFields()
  hasQueried.value = false
  errorMsg.value = ''
  rawResponse.value = ''
  schedules.value = []
}
</script>

<style scoped>
.schedule-check-view {
  max-width: 1100px;
  margin: 0 auto;
}

.page-title {
  margin: 0 0 4px 0;
  font-size: 22px;
}

.page-desc {
  margin: 0 0 16px 0;
  color: #666;
  font-size: 13px;
}

.form-card {
  margin-bottom: 16px;
}

.result-card {
  margin-bottom: 16px;
}

.result-header {
  margin-bottom: 4px;
}

.result-alert {
  margin-top: 0;
}

.loading-tip {
  margin-left: 12px;
  color: #409eff;
  font-size: 13px;
}

.raw-collapse {
  margin-top: 16px;
}

.raw-response {
  background: #272822;
  color: #f8f8f2;
  padding: 12px 16px;
  border-radius: 6px;
  max-height: 400px;
  overflow: auto;
  font-size: 12px;
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-all;
  margin: 0;
}
</style>
