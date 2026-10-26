<template>
  <div class="doc-converter">
    <div class="converter-container">
      <div class="header-section">
        <div class="title-area">
          <h1 class="main-title">文档格式转换</h1>
          <p class="subtitle">支持 PDF、Word、Excel、PPT 等格式转换为 Markdown</p>
        </div>
        <div class="status-indicator">
          <span class="status-dot" :class="{ active: markitdownAvailable }"></span>
          <span class="status-text">{{ markitdownAvailable ? 'MarkItDown 已就绪' : 'MarkItDown 未安装' }}</span>
        </div>
      </div>

      <div class="upload-zone"
           @drop.prevent="handleDrop"
           @dragover.prevent="dragOver = true"
           @dragleave.prevent="dragOver = false"
           :class="{ 'drag-over': dragOver }">
        <input
          ref="fileInput"
          type="file"
          multiple
          :accept="acceptedFormats"
          @change="handleFileSelect"
          style="display: none"
        />

        <div class="upload-content" @click="triggerFileSelect">
          <div class="upload-icon">
            <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
              <polyline points="17 8 12 3 7 8"></polyline>
              <line x1="12" y1="3" x2="12" y2="15"></line>
            </svg>
          </div>
          <div class="upload-text">
            <h3>拖拽文件到此处或点击选择</h3>
            <p>支持单个或多个文件同时上传</p>
          </div>
        </div>
      </div>

      <div v-if="selectedFiles.length > 0" class="file-list-section">
        <div class="file-list-header">
          <span class="file-count">已选择 {{ selectedFiles.length }} 个文件</span>
          <div class="file-actions">
            <el-button size="small" @click="clearFiles">清空</el-button>
            <el-button size="small" type="primary" @click="addMoreFiles">添加更多</el-button>
          </div>
        </div>

        <div class="file-list">
          <div v-for="(file, index) in selectedFiles" :key="index" class="file-item">
            <div class="file-icon">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                <polyline points="14 2 14 8 20 8"></polyline>
              </svg>
            </div>
            <div class="file-info">
              <div class="file-name">{{ file.name }}</div>
              <div class="file-size">{{ formatFileSize(file.size) }}</div>
            </div>
            <div class="file-status" v-if="conversionResults[index]">
              <el-tag v-if="conversionResults[index].success" type="success" size="small">成功</el-tag>
              <el-tag v-else type="danger" size="small">失败</el-tag>
            </div>
            <div class="file-remove" @click="removeFile(index)">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </div>
          </div>
        </div>

        <div class="options-section">
          <h4>转换选项</h4>
          <div class="options-grid">
            <div class="option-item">
              <el-switch v-model="options.ocrEnabled" />
              <span class="option-label">启用 OCR</span>
            </div>
            <div class="option-item">
              <el-switch v-model="options.preserveImages" />
              <span class="option-label">保留图片</span>
            </div>
          </div>
        </div>

        <div class="action-buttons">
          <el-button
            type="primary"
            size="large"
            :loading="loading"
            :disabled="loading"
            @click="startConversion">
            {{ loading ? '转换中...' : `开始转换 ${selectedFiles.length} 个文件` }}
          </el-button>
        </div>
      </div>

      <div v-if="conversionResults.length > 0" class="results-section">
        <el-divider content-position="left">转换结果</el-divider>

        <div class="results-summary">
          <div class="summary-item success">
            <span class="summary-number">{{ successCount }}</span>
            <span class="summary-label">成功</span>
          </div>
          <div class="summary-item failed">
            <span class="summary-number">{{ failedCount }}</span>
            <span class="summary-label">失败</span>
          </div>
        </div>

        <div class="results-list">
          <div
            v-for="(result, index) in conversionResults"
            :key="index"
            class="result-item"
            v-show="result.success">
            <div class="result-header">
              <div class="result-title">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                  <polyline points="14 2 14 8 20 8"></polyline>
                </svg>
                <span>{{ result.filename }}.md</span>
              </div>
              <div class="result-actions">
                <el-button size="small" type="primary" @click="downloadFile(result)">
                  下载
                </el-button>
                <el-button size="small" @click="viewPreview(result)">
                  预览
                </el-button>
              </div>
            </div>

            <div v-if="result.metadata" class="result-metadata">
              <span class="meta-item">
                <span class="meta-label">字符数:</span>
                <span class="meta-value">{{ result.metadata.character_count || 0 }}</span>
              </span>
              <span class="meta-item">
                <span class="meta-label">文件大小:</span>
                <span class="meta-value">{{ formatFileSize(result.markdown?.length || 0) }}</span>
              </span>
            </div>

            <div v-if="selectedPreview === index" class="result-preview">
              <div class="preview-header">
                <span>预览</span>
                <el-button size="small" @click="selectedPreview = -1">关闭</el-button>
              </div>
              <div class="preview-content" v-html="renderMarkdown(result.markdown)"></div>
            </div>
          </div>
        </div>

        <div class="results-actions">
          <el-button type="success" size="large" @click="downloadAll">
            全部下载
          </el-button>
          <el-button size="large" @click="resetConversion">
            重新转换
          </el-button>
        </div>
      </div>

      <div class="formats-info">
        <el-collapse>
          <el-collapse-item title="支持的格式" name="formats">
            <div class="formats-grid">
              <div class="format-item">
                <span class="format-name">PDF</span>
                <span class="format-ext">.pdf</span>
              </div>
              <div class="format-item">
                <span class="format-name">Word</span>
                <span class="format-ext">.docx, .doc</span>
              </div>
              <div class="format-item">
                <span class="format-name">Excel</span>
                <span class="format-ext">.xlsx, .xls, .csv</span>
              </div>
              <div class="format-item">
                <span class="format-name">PowerPoint</span>
                <span class="format-ext">.pptx, .ppt</span>
              </div>
              <div class="format-item">
                <span class="format-name">HTML</span>
                <span class="format-ext">.html, .htm</span>
              </div>
              <div class="format-item">
                <span class="format-name">文本</span>
                <span class="format-ext">.txt, .md, .json</span>
              </div>
              <div class="format-item">
                <span class="format-name">图片</span>
                <span class="format-ext">.jpg, .png (OCR)</span>
              </div>
              <div class="format-item">
                <span class="format-name">EPUB</span>
                <span class="format-ext">.epub</span>
              </div>
            </div>
          </el-collapse-item>
        </el-collapse>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

interface FileItem {
  name: string
  size: number
  file: File
}

interface ConversionResult {
  success: boolean
  filename: string
  markdown?: string
  metadata?: any
  error?: string
}

const fileInput = ref<HTMLInputElement>()
const dragOver = ref(false)
const selectedFiles = ref<FileItem[]>([])
const conversionResults = ref<ConversionResult[]>([])
const selectedPreview = ref(-1)
const loading = ref(false)
const markitdownAvailable = ref(false)

const options = reactive({
  ocrEnabled: true,
  preserveImages: true
})

const acceptedFormats = '.pdf,.docx,.doc,.xlsx,.xls,.csv,.pptx,.ppt,.html,.htm,.txt,.md,.json,.epub,.jpg,.jpeg,.png,.gif,.bmp,.webp'

const successCount = computed(() => {
  return conversionResults.value.filter(r => r.success).length
})

const failedCount = computed(() => {
  return conversionResults.value.filter(r => !r.success).length
})

const triggerFileSelect = () => {
  fileInput.value?.click()
}

const handleFileSelect = (event: Event) => {
  const input = event.target as HTMLInputElement
  if (input.files) {
    addFiles(Array.from(input.files))
  }
}

const handleDrop = (event: DragEvent) => {
  dragOver.value = false
  if (event.dataTransfer?.files) {
    addFiles(Array.from(event.dataTransfer.files))
  }
}

const addFiles = (files: File[]) => {
  const validFiles = files.filter(file => {
    const ext = '.' + file.name.split('.').pop()?.toLowerCase()
    return acceptedFormats.includes(ext)
  })

  if (validFiles.length !== files.length) {
    ElMessage.warning('部分文件格式不支持，已过滤')
  }

  validFiles.forEach(file => {
    selectedFiles.value.push({
      name: file.name,
      size: file.size,
      file: file
    })
  })
}

const addMoreFiles = () => {
  triggerFileSelect()
}

const clearFiles = () => {
  selectedFiles.value = []
  conversionResults.value = []
  selectedPreview.value = -1
}

const removeFile = (index: number) => {
  selectedFiles.value.splice(index, 1)
}

const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
}

const startConversion = async () => {
  if (selectedFiles.value.length === 0) {
    ElMessage.warning('请先选择文件')
    return
  }

  loading.value = true
  conversionResults.value = []

  try {
    const formData = new FormData()
    selectedFiles.value.forEach((item) => {
      formData.append('files', item.file)
    })
    formData.append('ocr_enabled', String(options.ocrEnabled))
    formData.append('preserve_images', String(options.preserveImages))

    const response = await axios.post('/api/v1/doc/convert-upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    if (response.data.success) {
      conversionResults.value = response.data.results
      ElMessage.success(`转换完成：${response.data.success_count} 成功，${response.data.failed_count} 失败`)
    } else {
      ElMessage.error('转换失败')
    }
  } catch (error: any) {
    console.error('Conversion error:', error)
    ElMessage.error(error.response?.data?.detail || '转换失败，请检查服务是否启动')
  } finally {
    loading.value = false
  }
}

const downloadFile = (result: ConversionResult) => {
  if (!result.markdown) return

  const blob = new Blob([result.markdown], { type: 'text/markdown;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${result.filename}.md`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}

const downloadAll = () => {
  const successResults = conversionResults.value.filter(r => r.success)
  if (successResults.length === 0) {
    ElMessage.warning('没有可下载的文件')
    return
  }

  successResults.forEach((result, index) => {
    setTimeout(() => {
      downloadFile(result)
    }, index * 500)
  })

  ElMessage.success(`开始下载 ${successResults.length} 个文件`)
}

const viewPreview = (result: ConversionResult) => {
  const index = conversionResults.value.indexOf(result)
  selectedPreview.value = selectedPreview.value === index ? -1 : index
}

const renderMarkdown = (markdown: string): string => {
  if (!markdown) return ''

  return markdown
    .replace(/^### (.*$)/gim, '<h3>$1</h3>')
    .replace(/^## (.*$)/gim, '<h2>$1</h2>')
    .replace(/^# (.*$)/gim, '<h1>$1</h1>')
    .replace(/\*\*(.*)\*\*/gim, '<strong>$1</strong>')
    .replace(/\*(.*)\*/gim, '<em>$1</em>')
    .replace(/\n/gim, '<br>')
}

const resetConversion = () => {
  clearFiles()
}

const checkMarkitdownStatus = async () => {
  try {
    const response = await axios.get('/api/v1/doc/markitdown-status')
    markitdownAvailable.value = response.data.available
  } catch (error) {
    markitdownAvailable.value = false
  }
}

checkMarkitdownStatus()
</script>

<style scoped>
.doc-converter {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 40px 20px;
}

.converter-container {
  max-width: 900px;
  margin: 0 auto;
  background: white;
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  overflow: hidden;
}

.header-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 40px;
  text-align: center;
}

.title-area {
  margin-bottom: 20px;
}

.main-title {
  font-size: 36px;
  font-weight: 700;
  margin: 0 0 10px 0;
}

.subtitle {
  font-size: 16px;
  opacity: 0.9;
  margin: 0;
}

.status-indicator {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.2);
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 14px;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #ff6b6b;
}

.status-dot.active {
  background: #51cf66;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.upload-zone {
  margin: 40px;
  border: 3px dashed #e0e0e0;
  border-radius: 12px;
  padding: 60px 40px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  background: #fafafa;
}

.upload-zone:hover,
.upload-zone.drag-over {
  border-color: #667eea;
  background: #f0f0ff;
  transform: scale(1.02);
}

.upload-icon {
  color: #667eea;
  margin-bottom: 20px;
}

.upload-text h3 {
  margin: 0 0 8px 0;
  color: #333;
  font-size: 20px;
}

.upload-text p {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.file-list-section {
  padding: 0 40px 40px;
}

.file-list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.file-count {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.file-actions {
  display: flex;
  gap: 10px;
}

.file-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 300px;
  overflow-y: auto;
}

.file-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.file-icon {
  color: #667eea;
  flex-shrink: 0;
}

.file-info {
  flex: 1;
  min-width: 0;
}

.file-name {
  font-weight: 600;
  color: #333;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.file-size {
  font-size: 12px;
  color: #666;
  margin-top: 4px;
}

.file-status {
  flex-shrink: 0;
}

.file-remove {
  color: #999;
  cursor: pointer;
  transition: color 0.2s;
  flex-shrink: 0;
}

.file-remove:hover {
  color: #ff6b6b;
}

.options-section {
  margin-top: 30px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.options-section h4 {
  margin: 0 0 16px 0;
  color: #333;
  font-size: 16px;
}

.options-grid {
  display: flex;
  gap: 24px;
}

.option-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.option-label {
  color: #666;
  font-size: 14px;
}

.action-buttons {
  margin-top: 30px;
  text-align: center;
}

.results-section {
  padding: 0 40px 40px;
}

.results-summary {
  display: flex;
  gap: 20px;
  margin: 20px 0;
}

.summary-item {
  flex: 1;
  padding: 20px;
  border-radius: 8px;
  text-align: center;
}

.summary-item.success {
  background: linear-gradient(135deg, #51cf66 0%, #40c057 100%);
  color: white;
}

.summary-item.failed {
  background: linear-gradient(135deg, #ff6b6b 0%, #fa5252 100%);
  color: white;
}

.summary-number {
  display: block;
  font-size: 36px;
  font-weight: 700;
}

.summary-label {
  font-size: 14px;
  opacity: 0.9;
}

.results-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-height: 400px;
  overflow-y: auto;
}

.result-item {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.result-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  color: #333;
}

.result-title svg {
  color: #667eea;
}

.result-actions {
  display: flex;
  gap: 8px;
}

.result-metadata {
  display: flex;
  gap: 20px;
  font-size: 13px;
  color: #666;
  margin-bottom: 12px;
}

.meta-item {
  display: flex;
  gap: 4px;
}

.meta-label {
  font-weight: 600;
}

.result-preview {
  margin-top: 12px;
  border-top: 1px solid #e9ecef;
  padding-top: 12px;
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  font-weight: 600;
  color: #333;
}

.preview-content {
  background: white;
  padding: 16px;
  border-radius: 6px;
  max-height: 300px;
  overflow-y: auto;
  font-size: 14px;
  line-height: 1.6;
}

.results-actions {
  display: flex;
  gap: 16px;
  margin-top: 24px;
  justify-content: center;
}

.formats-info {
  padding: 0 40px 40px;
}

.formats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 12px;
  margin-top: 16px;
}

.format-item {
  display: flex;
  justify-content: space-between;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 6px;
}

.format-name {
  font-weight: 600;
  color: #333;
}

.format-ext {
  color: #666;
  font-size: 13px;
}
</style>
