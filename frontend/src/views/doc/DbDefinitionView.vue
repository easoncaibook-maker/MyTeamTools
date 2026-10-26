<template>
  <div class="db-definition">
    <div class="container">
      <div class="header-section">
        <h1 class="main-title">数据库定义</h1>
        <p class="subtitle">浏览 CinemaBO 数据库表结构和字段定义</p>
      </div>

      <div class="search-section">
        <el-input
          v-model="searchQuery"
          placeholder="搜索表名或字段..."
          size="large"
          clearable
          @input="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
      </div>

      <div class="main-content">
        <div class="left-panel">
          <div class="table-list">
            <h3>数据表列表 ({{ filteredTables.length }})</h3>
            <div class="table-items">
              <div
                v-for="table in filteredTables"
                :key="table.name"
                class="table-item"
                :class="{ active: selectedTable === table.name }"
                @click="selectTable(table.name)"
              >
                <span class="table-icon">📋</span>
                <span class="table-name">{{ table.name }}</span>
                <span class="table-count">{{ table.fieldCount }} 字段</span>
              </div>
            </div>
          </div>
        </div>

        <div class="right-panel">
          <div v-if="selectedTable" class="table-detail">
            <div class="detail-header">
              <h2>{{ selectedTable }}</h2>
              <el-tag type="info">{{ tableFields.length }} 个字段</el-tag>
            </div>

            <div class="detail-content">
              <table class="field-table">
                <thead>
                  <tr>
                    <th>字段名</th>
                    <th>类型</th>
                    <th>说明</th>
                    <th>约束</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="field in tableFields" :key="field.name">
                    <td class="field-name">{{ field.name }}</td>
                    <td class="field-type">{{ field.type }}</td>
                    <td class="field-desc">{{ field.description }}</td>
                    <td class="field-constraints">
                      <el-tag
                        v-for="constraint in field.constraints"
                        :key="constraint"
                        size="small"
                        :type="getConstraintType(constraint)"
                      >
                        {{ constraint }}
                      </el-tag>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <div class="detail-actions">
              <el-button type="primary" @click="generateSelectSql">
                生成 SELECT 语句
              </el-button>
              <el-button @click="copyTableSchema">复制表结构</el-button>
            </div>

            <div v-if="generatedSql" class="sql-preview">
              <h4>生成的 SQL</h4>
              <pre>{{ generatedSql }}</pre>
              <el-button type="success" @click="copySql">复制 SQL</el-button>
            </div>
          </div>

          <div v-else class="empty-state">
            <p>从左侧列表选择一个数据表查看字段详情</p>
          </div>
        </div>
      </div>

      <div class="categories-section">
        <el-collapse v-model="activeCategories">
          <el-collapse-item title="表分类" name="categories">
            <div class="category-tags">
              <el-tag
                v-for="category in tableCategories"
                :key="category"
                :type="selectedCategory === category ? 'primary' : 'info'"
                class="category-tag"
                @click="toggleCategory(category)"
              >
                {{ category }}
              </el-tag>
            </div>
          </el-collapse-item>
        </el-collapse>
      </div>

      <div class="quick-stats">
        <div class="stat-item">
          <span class="stat-number">{{ tableList.length }}</span>
          <span class="stat-label">数据表</span>
        </div>
        <div class="stat-item">
          <span class="stat-number">{{ totalFields }}</span>
          <span class="stat-label">总字段数</span>
        </div>
        <div class="stat-item">
          <span class="stat-number">{{ tableCategories.length }}</span>
          <span class="stat-label">分类数</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import axios from 'axios'

interface TableInfo {
  name: string
  fieldCount: number
  category?: string
}

interface FieldInfo {
  name: string
  type: string
  description: string
  constraints: string[]
}

const searchQuery = ref('')
const selectedTable = ref('')
const selectedCategory = ref('')
const activeCategories = ref(['categories'])
const tableList = ref<TableInfo[]>([])
const tableFields = ref<FieldInfo[]>([])
const generatedSql = ref('')

const API_BASE = '/api/v1/db'

const tableCategories = computed(() => {
  const categories = new Set<string>()
  tableList.value.forEach(table => {
    if (table.category) {
      categories.add(table.category)
    }
  })
  return Array.from(categories).sort()
})

const filteredTables = computed(() => {
  let tables = tableList.value

  if (selectedCategory.value) {
    tables = tables.filter(t => t.category === selectedCategory.value)
  }

  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    tables = tables.filter(t =>
      t.name.toLowerCase().includes(query)
    )
  }

  return tables
})

const totalFields = computed(() => {
  return tableList.value.reduce((sum, table) => sum + table.fieldCount, 0)
})

const loadTableList = async () => {
  try {
    const response = await axios.get(`${API_BASE}/tables`)
    if (response.data.success) {
      tableList.value = response.data.tables || []
    }
  } catch (error) {
    const tables = [
      { name: 'tblCinema', fieldCount: 30, category: '影院管理' },
      { name: 'tblSession', fieldCount: 45, category: '场次管理' },
      { name: 'tblTicketType', fieldCount: 15, category: '票务' },
      { name: 'tblFilm', fieldCount: 25, category: '影片' },
      { name: 'tblScreen', fieldCount: 12, category: '影厅' },
      { name: 'tblItem', fieldCount: 20, category: '商品' },
      { name: 'tblPaymentHistory', fieldCount: 18, category: '财务' },
      { name: 'tblBooking_Header', fieldCount: 22, category: '预订' },
      { name: 'tblPOS_Sess', fieldCount: 16, category: 'POS' },
      { name: 'tblFund_Transaction', fieldCount: 24, category: '财务' }
    ]
    tableList.value = tables
  }
}

const selectTable = async (tableName: string) => {
  selectedTable.value = tableName
  generatedSql.value = ''

  try {
    const response = await axios.get(`${API_BASE}/table/${tableName}`)
    if (response.data.success) {
      tableFields.value = response.data.fields || []
    }
  } catch (error) {
    tableFields.value = getMockFields(tableName)
  }
}

const getMockFields = (tableName: string): FieldInfo[] => {
  const mockFields: Record<string, FieldInfo[]> = {
    'tblCinema': [
      { name: 'Cinema_strCode', type: 'varchar(4)', description: '影院代码', constraints: ['PK'] },
      { name: 'Cinema_strName', type: 'varchar(50)', description: '影院名称', constraints: [] },
      { name: 'Cinema_strShortName', type: 'varchar(12)', description: '简称', constraints: [] },
      { name: 'Cinema_intMaxScreens', type: 'smallint', description: '最大影厅数', constraints: [] },
      { name: 'Cinema_strIssueDate', type: 'varchar(14)', description: '许可证发放日期', constraints: [] },
      { name: 'Cinema_strLicenceNo', type: 'varchar(14)', description: '许可证编号', constraints: [] },
      { name: 'Cinema_strLicenceExpiryDate', type: 'varchar(14)', description: '许可证到期日期', constraints: [] },
      { name: 'Cinema_strNationalId', type: 'varchar(12)', description: '国家ID', constraints: [] },
      { name: 'Cinema_dtmModifiedDate', type: 'datetime', description: '最后修改时间', constraints: [] },
      { name: 'HOPK', type: 'varchar(4)', description: 'HO下载标识', constraints: [] }
    ],
    'tblSession': [
      { name: 'Session_lngSessionId', type: 'int', description: '场次ID', constraints: ['PK'] },
      { name: 'Session_dtmRealShow', type: 'datetime', description: '实际放映时间', constraints: [] },
      { name: 'Film_strCode', type: 'char(10)', description: '影片代码', constraints: ['FK'] },
      { name: 'ScreenL_intId', type: 'int', description: '影厅ID', constraints: ['FK'] },
      { name: 'Session_strStatus', type: 'char(1)', description: '场次状态', constraints: [] },
      { name: 'Session_strSalesChannels', type: 'varchar(60)', description: '销售渠道', constraints: [] },
      { name: 'Session_strAttributes', type: 'nvarchar(100)', description: '场次特征', constraints: [] },
      { name: 'Format_strCode', type: 'varchar(10)', description: '制式代码', constraints: [] },
      { name: 'Session_strStopSales', type: 'char(1)', description: '停止销售', constraints: [] },
      { name: 'Session_intPrintID', type: 'int', description: '打印ID', constraints: [] }
    ],
    'tblFilm': [
      { name: 'Film_strCode', type: 'char(10)', description: '影片代码', constraints: ['PK'] },
      { name: 'Film_strName', type: 'nvarchar(100)', description: '影片名称', constraints: [] },
      { name: 'Film_strAltName', type: 'nvarchar(100)', description: '别名', constraints: [] },
      { name: 'Film_strClassification', type: 'char(1)', description: '分级', constraints: [] },
      { name: 'Film_intDuration', type: 'int', description: '时长(分钟)', constraints: [] },
      { name: 'Film_strGenre', type: 'varchar(50)', description: '类型', constraints: [] },
      { name: 'Film_strDirector', type: 'varchar(100)', description: '导演', constraints: [] }
    ]
  }

  return mockFields[tableName] || [
    { name: 'ID', type: 'int', description: 'ID', constraints: ['PK'] },
    { name: 'Name', type: 'varchar(50)', description: '名称', constraints: [] },
    { name: 'CreatedAt', type: 'datetime', description: '创建时间', constraints: [] },
    { name: 'UpdatedAt', type: 'datetime', description: '更新时间', constraints: [] }
  ]
}

const toggleCategory = (category: string) => {
  selectedCategory.value = selectedCategory.value === category ? '' : category
}

const handleSearch = () => {
  selectedTable.value = ''
}

const generateSelectSql = () => {
  if (!selectedTable.value) return

  const fields = tableFields.value.map(f => f.name).join(',\n    ')
  const sql = `-- 查询 ${selectedTable.value} 表\nSELECT \n    ${fields}\nFROM ${selectedTable.value}\nWHERE 1=1;`

  generatedSql.value = sql
}

const copyTableSchema = () => {
  if (!selectedTable.value) return

  const fields = tableFields.value.map(f => {
    const constraints = f.constraints.length ? ' -- ' + f.constraints.join(', ') : ''
    return `${f.name.padEnd(30)} ${f.type.padEnd(20)} ${f.description}${constraints}`
  }).join('\n')

  const schema = `-- ${selectedTable.value} 表结构\n-- 字段数: ${tableFields.value.length}\n\n${fields}`

  navigator.clipboard.writeText(schema)
    .then(() => ElMessage.success('表结构已复制'))
    .catch(() => ElMessage.error('复制失败'))
}

const copySql = () => {
  if (!generatedSql.value) return

  navigator.clipboard.writeText(generatedSql.value)
    .then(() => ElMessage.success('SQL 已复制'))
    .catch(() => ElMessage.error('复制失败'))
}

const getConstraintType = (constraint: string): string => {
  const typeMap: Record<string, string> = {
    'PK': 'danger',
    'FK': 'warning',
    'NULL': 'info',
    'NOT NULL': 'success'
  }
  return typeMap[constraint] || 'info'
}

onMounted(() => {
  loadTableList()
})
</script>

<style scoped>
.db-definition {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 40px 20px;
}

.container {
  max-width: 1400px;
  margin: 0 auto;
}

.header-section {
  text-align: center;
  color: white;
  margin-bottom: 40px;
}

.main-title {
  font-size: 42px;
  font-weight: 700;
  margin: 0 0 10px 0;
}

.subtitle {
  font-size: 18px;
  opacity: 0.9;
  margin: 0;
}

.search-section {
  margin-bottom: 30px;
}

.main-content {
  display: grid;
  grid-template-columns: 350px 1fr;
  gap: 30px;
  margin-bottom: 30px;
}

.left-panel {
  background: white;
  border-radius: 16px;
  padding: 20px;
  max-height: 600px;
  overflow-y: auto;
}

.table-list h3 {
  margin: 0 0 15px 0;
  color: #333;
}

.table-items {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.table-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.table-item:hover {
  background: #e9ecef;
}

.table-item.active {
  background: #667eea;
  color: white;
}

.table-icon {
  font-size: 20px;
}

.table-name {
  flex: 1;
  font-weight: 600;
  font-size: 14px;
}

.table-count {
  font-size: 12px;
  opacity: 0.7;
}

.right-panel {
  background: white;
  border-radius: 16px;
  padding: 30px;
  min-height: 400px;
}

.table-detail {
  height: 100%;
}

.detail-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 20px;
}

.detail-header h2 {
  margin: 0;
  color: #333;
  font-size: 24px;
}

.detail-content {
  margin-bottom: 20px;
  overflow-x: auto;
}

.field-table {
  width: 100%;
  border-collapse: collapse;
}

.field-table th {
  text-align: left;
  padding: 12px;
  background: #f5f7fa;
  color: #333;
  font-weight: 600;
  border-bottom: 2px solid #e0e0e0;
}

.field-table td {
  padding: 12px;
  border-bottom: 1px solid #f0f0f0;
}

.field-name {
  font-weight: 600;
  color: #667eea;
  font-family: 'Courier New', monospace;
}

.field-type {
  color: #666;
  font-family: 'Courier New', monospace;
  font-size: 13px;
}

.field-desc {
  color: #333;
}

.field-constraints {
  display: flex;
  gap: 5px;
  flex-wrap: wrap;
}

.detail-actions {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.sql-preview {
  background: #f5f7fa;
  padding: 20px;
  border-radius: 8px;
}

.sql-preview h4 {
  margin: 0 0 10px 0;
  color: #333;
}

.sql-preview pre {
  background: #282c34;
  color: #abb2bf;
  padding: 15px;
  border-radius: 6px;
  overflow-x: auto;
  font-size: 13px;
  line-height: 1.5;
}

.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 300px;
  color: #999;
  font-size: 16px;
}

.categories-section {
  background: white;
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 30px;
}

.category-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.category-tag {
  cursor: pointer;
}

.quick-stats {
  display: flex;
  gap: 30px;
  justify-content: center;
}

.stat-item {
  background: white;
  padding: 20px 40px;
  border-radius: 12px;
  text-align: center;
}

.stat-number {
  display: block;
  font-size: 36px;
  font-weight: 700;
  color: #667eea;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

@media (max-width: 1024px) {
  .main-content {
    grid-template-columns: 1fr;
  }

  .quick-stats {
    flex-wrap: wrap;
  }
}
</style>
