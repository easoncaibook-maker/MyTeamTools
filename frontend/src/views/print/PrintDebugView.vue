<template>
  <div class="print-debug-view">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>打印模板调试</span>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <el-tab-pane label="原生票版" name="native">
          <div class="editor-container">
            <div class="editor-toolbar">
              <el-upload
                ref="nativeUploadRef"
                :auto-upload="false"
                :limit="1"
                accept=".xaml"
                :on-change="handleNativeFileChange"
              >
                <el-button type="primary" size="small">
                  <el-icon><Upload /></el-icon> 上传 XAML 文件
                </el-button>
              </el-upload>
              <el-button type="success" size="small" @click="saveNativeTemplate" :disabled="!nativeElements.length">
                <el-icon><Download /></el-icon> 保存票版
              </el-button>
              <el-button size="small" @click="clearNativeEditor">
                <el-icon><Delete /></el-icon> 清空
              </el-button>
              <el-divider direction="vertical" />
              <span style="font-size: 12px; color: #606266;">缩放:</span>
              <el-button size="small" @click="nativeScale = Math.max(0.25, nativeScale - 0.25)">-</el-button>
              <el-input-number v-model="nativeScale" :min="0.25" :max="4" :step="0.25" size="small" controls-position="right" style="width: 100px" />
              <el-button size="small" @click="nativeScale = Math.min(4, nativeScale + 0.25)">+</el-button>
              <el-button size="small" @click="nativeScale = 1">100%</el-button>
            </div>

            <div class="editor-content">
              <div class="canvas-area">
                <div v-if="!nativeElements.length" class="empty-state">
                  <el-empty description="请上传 XAML 文件开始编辑" />
                </div>
                <div
                  v-else
                  class="canvas-wrapper"
                  :style="{ transform: `scale(${nativeScale})` }"
                >
                  <div
                    class="template-canvas"
                    :style="canvasStyle"
                    tabindex="0"
                    @keydown="handleKeyDown"
                    @click="deselectElement"
                  >
                  <div
                    v-for="(elem, idx) in nativeElements"
                    :key="idx"
                    :class="['canvas-element', { selected: selectedElementIdx === idx }]"
                    :style="getElementStyle(elem)"
                    @click.stop="selectElement(idx)"
                    @mousedown="startDrag($event, idx)"
                  >
                    <span v-if="elem.type === 'TextBlock'" class="element-text">{{ elem.properties.Text || elem.properties.text || '' }}</span>
                    <span v-else-if="elem.type === 'Rectangle'" class="element-rect"></span>
                    <span v-else-if="elem.type === 'Ellipse'" class="element-ellipse"></span>
                    <span v-else-if="elem.type === 'Image'" class="element-image">📷</span>
                    <span v-else-if="elem.type === 'Border'" class="element-border"></span>
                    <span v-else-if="elem.type === 'Line'" class="element-line"></span>
                    <span v-else class="element-label">{{ elem.type }}</span>

                    <div v-if="selectedElementIdx === idx" class="resize-handles">
                      <div class="handle n" @mousedown.stop="startResize($event, idx, 'n')"></div>
                      <div class="handle s" @mousedown.stop="startResize($event, idx, 's')"></div>
                      <div class="handle e" @mousedown.stop="startResize($event, idx, 'e')"></div>
                      <div class="handle w" @mousedown.stop="startResize($event, idx, 'w')"></div>
                      <div class="handle nw" @mousedown.stop="startResize($event, idx, 'nw')"></div>
                      <div class="handle ne" @mousedown.stop="startResize($event, idx, 'ne')"></div>
                      <div class="handle sw" @mousedown.stop="startResize($event, idx, 'sw')"></div>
                      <div class="handle se" @mousedown.stop="startResize($event, idx, 'se')"></div>
                    </div>
                  </div>
                  </div>
                </div>
              </div>

              <div class="properties-panel">
                <h4>元素属性</h4>
                <div v-if="selectedElement" class="property-form">
                  <el-descriptions :column="1" border size="small">
                    <el-descriptions-item label="类型">{{ selectedElement.type }}</el-descriptions-item>
                    <el-descriptions-item label="Canvas.Left">
                      <el-input-number v-model="selectedElement.properties['Canvas.Left']" size="small" controls-position="right" />
                    </el-descriptions-item>
                    <el-descriptions-item label="Canvas.Top">
                      <el-input-number v-model="selectedElement.properties['Canvas.Top']" size="small" controls-position="right" />
                    </el-descriptions-item>
                    <el-descriptions-item label="Width">
                      <el-input-number v-model="selectedElement.properties.Width" size="small" controls-position="right" />
                    </el-descriptions-item>
                    <el-descriptions-item label="Height">
                      <el-input-number v-model="selectedElement.properties.Height" size="small" controls-position="right" />
                    </el-descriptions-item>
                    <el-descriptions-item v-if="selectedElement.properties.Text" label="Text">
                      <el-input v-model="selectedElement.properties.Text" size="small" />
                    </el-descriptions-item>
                    <el-descriptions-item v-if="selectedElement.properties.FontSize" label="FontSize">
                      <el-input-number v-model="selectedElement.properties.FontSize" size="small" />
                    </el-descriptions-item>
                  </el-descriptions>
                </div>
                <div v-else class="no-selection">
                  <p>点击选择元素以查看/编辑属性</p>
                </div>

                <div class="element-list">
                  <h5>元素列表 ({{ nativeElements.length }})</h5>
                  <div
                    v-for="(elem, idx) in nativeElements"
                    :key="idx"
                    :class="['element-item', { selected: selectedElementIdx === idx }]"
                    @click="selectElement(idx)"
                  >
                    <span class="elem-type">{{ elem.type }}</span>
                    <span class="elem-text">{{ getElemPreview(elem) }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="WebPOS 票版" name="webpos">
          <div class="editor-container">
            <div class="editor-toolbar">
              <el-upload
                ref="webposUploadRef"
                :auto-upload="false"
                :limit="1"
                accept=".json"
                :on-change="handleWebposFileChange"
              >
                <el-button type="primary" size="small">
                  <el-icon><Upload /></el-icon> 上传 JSON 文件
                </el-button>
              </el-upload>
              <el-button type="success" size="small" @click="saveWebposTemplate" :disabled="!webposElements.length">
                <el-icon><Download /></el-icon> 保存票版
              </el-button>
              <el-button size="small" @click="clearWebposEditor">
                <el-icon><Delete /></el-icon> 清空
              </el-button>
              <el-divider direction="vertical" />
              <span style="font-size: 12px; color: #606266;">缩放:</span>
              <el-button size="small" @click="webposScale = Math.max(0.25, webposScale - 0.25)">-</el-button>
              <el-input-number v-model="webposScale" :min="0.25" :max="4" :step="0.25" size="small" controls-position="right" style="width: 100px" />
              <el-button size="small" @click="webposScale = Math.min(4, webposScale + 0.25)">+</el-button>
              <el-button size="small" @click="webposScale = 1">100%</el-button>
            </div>

            <div class="editor-content">
              <div class="canvas-area">
                <div v-if="!webposElements.length" class="empty-state">
                  <el-empty description="请上传 JSON 文件开始编辑" />
                </div>
                <div
                  v-else
                  class="canvas-wrapper"
                  :style="{ transform: `scale(${webposScale})` }"
                >
                  <div
                    class="template-canvas"
                    :style="webposCanvasStyle"
                    tabindex="0"
                    @keydown="handleWebposKeyDown"
                    @click="deselectWebposElement"
                  >
                    <div
                      v-for="(elem, idx) in webposElements"
                      :key="idx"
                      :class="['canvas-element', { selected: selectedWebposElementIdx === idx }]"
                      :style="getWebposElementStyle(elem)"
                      @click.stop="selectWebposElement(idx)"
                      @mousedown="startWebposDrag($event, idx)"
                    >
                      <span class="element-text">{{ elem.name || elem.text || elem.type || '元素' }}</span>
                      <div v-if="selectedWebposElementIdx === idx" class="resize-handles">
                        <div class="handle n" @mousedown.stop="startWebposResize($event, idx, 'n')"></div>
                        <div class="handle s" @mousedown.stop="startWebposResize($event, idx, 's')"></div>
                        <div class="handle e" @mousedown.stop="startWebposResize($event, idx, 'e')"></div>
                        <div class="handle w" @mousedown.stop="startWebposResize($event, idx, 'w')"></div>
                        <div class="handle nw" @mousedown.stop="startWebposResize($event, idx, 'nw')"></div>
                        <div class="handle ne" @mousedown.stop="startWebposResize($event, idx, 'ne')"></div>
                        <div class="handle sw" @mousedown.stop="startWebposResize($event, idx, 'sw')"></div>
                        <div class="handle se" @mousedown.stop="startWebposResize($event, idx, 'se')"></div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <div class="properties-panel">
                <h4>元素属性</h4>
                <div v-if="selectedWebposElement" class="property-form">
                  <el-descriptions :column="1" border size="small">
                    <el-descriptions-item label="类型">{{ selectedWebposElement.type }}</el-descriptions-item>
                    <el-descriptions-item label="X">
                      <el-input-number v-model="selectedWebposElement.x" size="small" controls-position="right" />
                    </el-descriptions-item>
                    <el-descriptions-item label="Y">
                      <el-input-number v-model="selectedWebposElement.y" size="small" controls-position="right" />
                    </el-descriptions-item>
                    <el-descriptions-item label="Width">
                      <el-input-number v-model="selectedWebposElement.width" size="small" controls-position="right" />
                    </el-descriptions-item>
                    <el-descriptions-item label="Height">
                      <el-input-number v-model="selectedWebposElement.height" size="small" controls-position="right" />
                    </el-descriptions-item>
                  </el-descriptions>
                </div>
                <div v-else class="no-selection">
                  <p>点击选择元素以查看/编辑属性</p>
                </div>
              </div>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Upload, Download, Delete } from '@element-plus/icons-vue'

interface NativeElement {
  type: string
  properties: Record<string, any>
}

interface WebposElement {
  type?: string
  name?: string
  text?: string
  x: number
  y: number
  width: number
  height: number
  fontSize?: number
}

const activeTab = ref('native')
const nativeUploadRef = ref()
const webposUploadRef = ref()
const nativeFileName = ref('')
const nativePageWidth = ref(400)
const nativePageHeight = ref(600)
const nativeScale = ref(1)
const webposScale = ref(1)

const nativeElements = ref<NativeElement[]>([])
const selectedElementIdx = ref<number | null>(null)
const webposElements = ref<WebposElement[]>([])
const selectedWebposElementIdx = ref<number | null>(null)

const isDragging = ref(false)
const dragStartX = ref(0)
const dragStartY = ref(0)
const dragElementStartX = ref(0)
const dragElementStartY = ref(0)

const isResizing = ref(false)
const resizeHandle = ref('')
const resizeStartX = ref(0)
const resizeStartY = ref(0)
const resizeElementStart: Record<string, number> = {}

const canvasStyle = computed(() => {
  return {
    width: nativePageWidth.value + 'px',
    height: nativePageHeight.value + 'px',
    background: '#fff',
    border: '1px solid #dcdfe6',
    position: 'relative',
    overflow: 'auto'
  }
})

const webposCanvasStyle = computed(() => {
  const bounds = getWebposBounds()
  const padding = 40
  const width = Math.max(bounds.maxX + padding, webposPageWidth.value)
  const height = Math.max(bounds.maxY + padding, webposPageHeight.value)
  return {
    width: width + 'px',
    height: height + 'px',
    background: '#fff',
    border: '1px solid #dcdfe6',
    position: 'relative',
    overflow: 'auto'
  }
})

const getWebposBounds = () => {
  let maxX = 0
  let maxY = 0
  webposElements.value.forEach(elem => {
    const right = (elem.x || 0) + (elem.width || 100)
    const bottom = (elem.y || 0) + (elem.height || 20)
    if (right > maxX) maxX = right
    if (bottom > maxY) maxY = bottom
  })
  return { maxX, maxY }
}

const selectedElement = computed(() => {
  if (selectedElementIdx.value === null) return null
  return nativeElements.value[selectedElementIdx.value]
})

const selectedWebposElement = computed(() => {
  if (selectedWebposElementIdx.value === null) return null
  return webposElements.value[selectedWebposElementIdx.value]
})

const handleNativeFileChange = async (file: any) => {
  nativeFileName.value = file.name
  try {
    const content = await file.raw.text()
    const parsed = parseXaml(content)
    nativeElements.value = parsed.elements
    nativePageWidth.value = parsed.pageWidth
    nativePageHeight.value = parsed.pageHeight
    selectedElementIdx.value = null
    ElMessage.success(`已加载 ${parsed.elements.length} 个元素，画布尺寸: ${parsed.pageWidth}x${parsed.pageHeight}`)
  } catch (error: any) {
    ElMessage.error('XAML 解析失败: ' + (error.message || '未知错误'))
  }
}

const parseXaml = (xml: string): { elements: NativeElement[], pageWidth: number, pageHeight: number } => {
  const elements: NativeElement[] = []

  const parser = new DOMParser()
  const doc = parser.parseFromString(xml, 'text/xml')

  let pageWidth = 400
  let pageHeight = 600

  const pageEl = doc.querySelector('Page')
  if (pageEl) {
    const w = pageEl.getAttribute('Width')
    const h = pageEl.getAttribute('Height')
    if (w) pageWidth = parseFloat(w)
    if (h) pageHeight = parseFloat(h)
  }

  const allElements = doc.querySelectorAll('*')
  allElements.forEach(el => {
    const type = el.tagName
    if (['Label', 'Image', 'TextBlock', 'Rectangle', 'Ellipse', 'Border', 'Path', 'Line'].includes(type)) {
      const props: Record<string, any> = {
        Name: el.getAttribute('Name') || el.getAttribute('x:Name') || '',
        Content: '',
        Margin: el.getAttribute('Margin') || '0,0,0,0',
        HorizontalAlignment: el.getAttribute('HorizontalAlignment') || 'Left',
        VerticalAlignment: el.getAttribute('VerticalAlignment') || 'Top',
        Width: el.getAttribute('Width') || '100',
        Height: el.getAttribute('Height') || '20',
        FontSize: el.getAttribute('FontSize') || '10',
        FontFamily: el.getAttribute('FontFamily') || 'Microsoft Sans',
        FontWeight: el.getAttribute('FontWeight') || 'Normal'
      }

      if (type === 'Label' || type === 'TextBlock') {
        const contentEl = el.querySelector('TextBlock')
        if (contentEl) {
          const tbEl = contentEl.querySelector('TextBlock.Text')
          if (tbEl && tbEl.textContent) {
            props.Content = tbEl.textContent.trim()
          } else if (contentEl.textContent) {
            props.Content = contentEl.textContent.trim()
          }
        } else {
          const content = el.getAttribute('Content')
          if (content) {
            props.Content = content.replace(/\{[^}]+\}/g, '[绑定]')
          }
        }
      }

      if (type === 'Image') {
        const source = el.getAttribute('Source')
        props.Content = source ? '📷 图片' : '📷 图片'
      }

      elements.push({ type, properties: props })
    }
  })

  return { elements, pageWidth, pageHeight }
}

const getElementStyle = (elem: NativeElement) => {
  const margin = elem.properties.Margin || '0,0,0,0'
  const marginParts = margin.split(',').map((v: string) => parseFloat(v.trim()) || 0)

  const left = marginParts[0]
  const top = marginParts[1]
  const width = parseFloat(elem.properties.Width) || 100
  const height = parseFloat(elem.properties.Height) || 20
  const fontSize = parseFloat(elem.properties.FontSize) || 10

  return {
    position: 'absolute',
    left: left + 'px',
    top: top + 'px',
    width: width + 'px',
    height: height + 'px',
    border: selectedElementIdx.value !== null && nativeElements.value[selectedElementIdx.value!] === elem ? '2px solid #409eff' : '1px dashed #999',
    boxSizing: 'border-box',
    cursor: 'move',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'flex-start',
    fontSize: fontSize + 'px',
    backgroundColor: getElementBgColor(elem.type),
    color: '#333',
    overflow: 'hidden',
    paddingLeft: '2px'
  }
}

const getElementBgColor = (type: string) => {
  switch (type) {
    case 'Label': return '#e3f2fd'
    case 'TextBlock': return '#e3f2fd'
    case 'Rectangle': return '#fff3e0'
    case 'Ellipse': return '#f3e5f5'
    case 'Image': return '#e8f5e9'
    case 'Border': return '#fffde7'
    case 'Line': return 'transparent'
    default: return '#f5f5f5'
  }
}

const getElemPreview = (elem: NativeElement) => {
  const name = elem.properties.Name || ''
  const text = elem.properties.Content || ''
  if (name) return name
  return (text || '').substring(0, 15) + ((text || '').length > 15 ? '...' : '')
}

const selectElement = (idx: number) => {
  selectedElementIdx.value = idx
}

const deselectElement = () => {
  selectedElementIdx.value = null
}

const startDrag = (e: MouseEvent, idx: number) => {
  isDragging.value = true
  dragStartX.value = e.clientX
  dragStartY.value = e.clientY
  const elem = nativeElements.value[idx]
  const margin = elem.properties.Margin || '0,0,0,0'
  const parts = margin.split(',').map((v: string) => parseFloat(v.trim()) || 0)
  dragElementStartX.value = parts[0]
  dragElementStartY.value = parts[1]
  selectElement(idx)

  document.addEventListener('mousemove', handleDrag)
  document.addEventListener('mouseup', stopDrag)
}

const handleDrag = (e: MouseEvent) => {
  if (!isDragging.value || selectedElementIdx.value === null) return

  const idx = selectedElementIdx.value
  const elem = nativeElements.value[idx]

  const margin = elem.properties.Margin || '0,0,0,0'
  const parts = margin.split(',').map((v: string) => parseFloat(v.trim()) || 0)

  parts[0] = dragElementStartX.value + (e.clientX - dragStartX.value)
  parts[1] = dragElementStartY.value + (e.clientY - dragStartY.value)

  elem.properties.Margin = parts.join(',')
}

const stopDrag = () => {
  isDragging.value = false
  document.removeEventListener('mousemove', handleDrag)
  document.removeEventListener('mouseup', stopDrag)
}

const startResize = (e: MouseEvent, idx: number, handle: string) => {
  isResizing.value = true
  resizeHandle.value = handle
  resizeStartX.value = e.clientX
  resizeStartY.value = e.clientY
  const elem = nativeElements.value[idx]
  resizeElementStart['width'] = parseFloat(elem.properties['Width'] || '100')
  resizeElementStart['height'] = parseFloat(elem.properties['Height'] || '30')
  const margin = elem.properties.Margin || '0,0,0,0'
  const parts = margin.split(',').map((v: string) => parseFloat(v.trim()) || 0)
  resizeElementStart['left'] = parts[0]
  resizeElementStart['top'] = parts[1]

  document.addEventListener('mousemove', handleResize)
  document.addEventListener('mouseup', stopResize)
}

const handleResize = (e: MouseEvent) => {
  if (!isResizing.value || selectedElementIdx.value === null) return

  const dx = e.clientX - resizeStartX.value
  const dy = e.clientY - resizeStartY.value
  const idx = selectedElementIdx.value
  const elem = nativeElements.value[idx]

  if (resizeHandle.value.includes('e')) {
    elem.properties['Width'] = resizeElementStart['width'] + dx
  }
  if (resizeHandle.value.includes('w')) {
    elem.properties['Width'] = resizeElementStart['width'] - dx
    const margin = elem.properties.Margin || '0,0,0,0'
    const parts = margin.split(',').map((v: string) => parseFloat(v.trim()) || 0)
    parts[0] = resizeElementStart['left'] + dx
    elem.properties.Margin = parts.join(',')
  }
  if (resizeHandle.value.includes('s')) {
    elem.properties['Height'] = resizeElementStart['height'] + dy
  }
  if (resizeHandle.value.includes('n')) {
    elem.properties['Height'] = resizeElementStart['height'] - dy
    const margin = elem.properties.Margin || '0,0,0,0'
    const parts = margin.split(',').map((v: string) => parseFloat(v.trim()) || 0)
    parts[1] = resizeElementStart['top'] + dy
    elem.properties.Margin = parts.join(',')
  }
}

const stopResize = () => {
  isResizing.value = false
  document.removeEventListener('mousemove', handleResize)
  document.removeEventListener('mouseup', stopResize)
}

const handleKeyDown = (e: KeyboardEvent) => {
  if (selectedElementIdx.value === null) return

  const step = e.shiftKey ? 10 : 1
  const idx = selectedElementIdx.value
  const elem = nativeElements.value[idx]

  const margin = elem.properties.Margin || '0,0,0,0'
  const parts = margin.split(',').map((v: string) => parseFloat(v.trim()) || 0)

  switch (e.key) {
    case 'ArrowLeft':
      parts[0] -= step
      e.preventDefault()
      break
    case 'ArrowRight':
      parts[0] += step
      e.preventDefault()
      break
    case 'ArrowUp':
      parts[1] -= step
      e.preventDefault()
      break
    case 'ArrowDown':
      parts[1] += step
      e.preventDefault()
      break
  }

  elem.properties.Margin = parts.join(',')
}

const saveNativeTemplate = () => {
  if (!nativeFileName.value) {
    ElMessage.warning('请先上传 XAML 文件')
    return
  }

  const timestamp = new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14)
  const baseName = nativeFileName.value.replace(/\.xaml$/i, '')
  const newXamlName = `${baseName}+${timestamp}.xaml`
  const newJsonName = `${baseName}+${timestamp}.json`

  const xamlContent = generateXaml(nativeElements.value)
  const jsonContent = JSON.stringify(nativeElements.value, null, 2)

  downloadFile(newXamlName, xamlContent, 'text/xml')
  downloadFile(newJsonName, jsonContent, 'application/json')

  ElMessage.success(`已保存: ${newXamlName}, ${newJsonName}`)
}

const generateXaml = (elements: NativeElement[]): string => {
  let xaml = `<?xml version="1.0" encoding="utf-8"?>
<Page xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
      xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
      Width="${nativePageWidth.value}"
      Height="${nativePageHeight.value}">
    <Grid>`

  elements.forEach(elem => {
    const name = elem.properties.Name ? `Name="${elem.properties.Name}"` : ''
    const content = elem.properties.Content ? `Content="${elem.properties.Content}"` : ''
    const margin = elem.properties.Margin ? `Margin="${elem.properties.Margin}"` : 'Margin="0,0,0,0"'
    const width = elem.properties.Width ? `Width="${elem.properties.Width}"` : ''
    const height = elem.properties.Height ? `Height="${elem.properties.Height}"` : ''
    const fontSize = elem.properties.FontSize ? `FontSize="${elem.properties.FontSize}"` : ''
    const fontFamily = elem.properties.FontFamily ? `FontFamily="${elem.properties.FontFamily}"` : 'FontFamily="Microsoft Sans"'
    const horizontalAlignment = elem.properties.HorizontalAlignment ? `HorizontalAlignment="${elem.properties.HorizontalAlignment}"` : 'HorizontalAlignment="Left"'
    const verticalAlignment = elem.properties.VerticalAlignment ? `VerticalAlignment="${elem.properties.VerticalAlignment}"` : 'VerticalAlignment="Top"'

    const props = [name, content, horizontalAlignment, verticalAlignment, margin, fontFamily, fontSize, width, height].filter(Boolean).join('\n               ')

    xaml += `\n        <${elem.type}\n               ${props} />`
  })

  xaml += '\n    </Grid>\n</Page>'
  return xaml
}

const downloadFile = (filename: string, content: string, mimeType: string) => {
  const blob = new Blob([content], { type: mimeType })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

const clearNativeEditor = () => {
  nativeElements.value = []
  selectedElementIdx.value = null
  nativeFileName.value = ''
  nativePageWidth.value = 400
  nativePageHeight.value = 600
  nativeScale.value = 1
  if (nativeUploadRef.value) {
    nativeUploadRef.value.clearFiles()
  }
}

const handleWebposFileChange = async (file: any) => {
  try {
    const content = await file.raw.text()
    const data = JSON.parse(content)
    const parsed = parseWebposJson(data)
    webposElements.value = parsed.elements
    webposPageWidth.value = parsed.pageWidth
    webposPageHeight.value = parsed.pageHeight
    selectedWebposElementIdx.value = null
    ElMessage.success(`已加载 ${parsed.elements.length} 个元素，画布尺寸: ${parsed.pageWidth}x${parsed.pageHeight}`)
  } catch (error: any) {
    ElMessage.error('JSON 解析失败: ' + (error.message || '未知错误'))
  }
}

const webposPageWidth = ref(600)
const webposPageHeight = ref(600)

const parseWebposJson = (data: any): { elements: WebposElement[], pageWidth: number, pageHeight: number } => {
  const elements: WebposElement[] = []

  let pageWidth = 300
  let pageHeight = 300

  if (data.TicketPaperSetting) {
    pageWidth = data.TicketPaperSetting.Width || 300
    pageHeight = data.TicketPaperSetting.Height || 300
  }

  const settings = data.TicketSettings || data.elements || data.items || []
  if (Array.isArray(settings)) {
    settings.forEach(item => {
      elements.push({
        type: item.Type === 1 ? 'Image' : 'Label',
        name: item.Code || '',
        text: item.FixedValue || '',
        x: item.LocationX || 0,
        y: item.LocationY || 0,
        width: item.Width || 100,
        height: item.Height || 20,
        fontSize: item.FontSize || 10,
        fontName: item.FontName || '黑体',
        isBold: item.IsBold || false,
        valueFormat: item.ValueFormat || ''
      })
    })
  }

  return { elements, pageWidth, pageHeight }
}

const getWebposElementStyle = (elem: WebposElement) => {
  const left = elem.x || 0
  const top = elem.y || 0
  const width = elem.width || 100
  const height = elem.height || 20
  const fontSize = elem.fontSize || 10

  return {
    position: 'absolute',
    left: left + 'px',
    top: top + 'px',
    width: width + 'px',
    height: height + 'px',
    border: selectedWebposElementIdx.value !== null && webposElements.value[selectedWebposElementIdx.value!] === elem ? '2px solid #409eff' : '1px dashed #999',
    boxSizing: 'border-box',
    cursor: 'move',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'flex-start',
    fontSize: fontSize + 'px',
    background: '#e8f5e9',
    overflow: 'hidden',
    paddingLeft: '2px'
  }
}

const selectWebposElement = (idx: number) => {
  selectedWebposElementIdx.value = idx
}

const deselectWebposElement = () => {
  selectedWebposElementIdx.value = null
}

const startWebposDrag = (e: MouseEvent, idx: number) => {
  isDragging.value = true
  dragStartX.value = e.clientX
  dragStartY.value = e.clientY
  const elem = webposElements.value[idx]
  dragElementStartX.value = elem.x || 0
  dragElementStartY.value = elem.y || 0
  selectWebposElement(idx)

  document.addEventListener('mousemove', handleWebposDrag)
  document.addEventListener('mouseup', stopWebposDrag)
}

const handleWebposDrag = (e: MouseEvent) => {
  if (!isDragging.value || selectedWebposElementIdx.value === null) return

  const dx = e.clientX - dragStartX.value
  const dy = e.clientY - dragStartY.value

  const idx = selectedWebposElementIdx.value
  webposElements.value[idx].x = dragElementStartX.value + dx
  webposElements.value[idx].y = dragElementStartY.value + dy
}

const stopWebposDrag = () => {
  isDragging.value = false
  document.removeEventListener('mousemove', handleWebposDrag)
  document.removeEventListener('mouseup', stopWebposDrag)
}

const startWebposResize = (e: MouseEvent, idx: number, handle: string) => {
  isResizing.value = true
  resizeHandle.value = handle
  resizeStartX.value = e.clientX
  resizeStartY.value = e.clientY
  const elem = webposElements.value[idx]
  resizeElementStart['width'] = elem.width || 100
  resizeElementStart['height'] = elem.height || 30
  resizeElementStart['x'] = elem.x || 0
  resizeElementStart['y'] = elem.y || 0

  document.addEventListener('mousemove', handleWebposResize)
  document.addEventListener('mouseup', stopWebposResize)
}

const handleWebposResize = (e: MouseEvent) => {
  if (!isResizing.value || selectedWebposElementIdx.value === null) return

  const dx = e.clientX - resizeStartX.value
  const dy = e.clientY - resizeStartY.value
  const idx = selectedWebposElementIdx.value

  if (resizeHandle.value.includes('e')) {
    webposElements.value[idx].width = resizeElementStart['width'] + dx
  }
  if (resizeHandle.value.includes('w')) {
    webposElements.value[idx].width = resizeElementStart['width'] - dx
    webposElements.value[idx].x = resizeElementStart['x'] + dx
  }
  if (resizeHandle.value.includes('s')) {
    webposElements.value[idx].height = resizeElementStart['height'] + dy
  }
  if (resizeHandle.value.includes('n')) {
    webposElements.value[idx].height = resizeElementStart['height'] - dy
    webposElements.value[idx].y = resizeElementStart['y'] + dy
  }
}

const stopWebposResize = () => {
  isResizing.value = false
  document.removeEventListener('mousemove', handleWebposResize)
  document.removeEventListener('mouseup', stopWebposResize)
}

const handleWebposKeyDown = (e: KeyboardEvent) => {
  if (selectedWebposElementIdx.value === null) return

  const step = e.shiftKey ? 10 : 1
  const idx = selectedWebposElementIdx.value

  switch (e.key) {
    case 'ArrowLeft':
      webposElements.value[idx].x = (webposElements.value[idx].x || 0) - step
      e.preventDefault()
      break
    case 'ArrowRight':
      webposElements.value[idx].x = (webposElements.value[idx].x || 0) + step
      e.preventDefault()
      break
    case 'ArrowUp':
      webposElements.value[idx].y = (webposElements.value[idx].y || 0) - step
      e.preventDefault()
      break
    case 'ArrowDown':
      webposElements.value[idx].y = (webposElements.value[idx].y || 0) + step
      e.preventDefault()
      break
  }
}

const saveWebposTemplate = () => {
  const originalFileName = webposUploadRef.value?.uploadFiles?.[0]?.name || 'template.json'
  const timestamp = new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14)
  const baseName = originalFileName.replace(/\.json$/i, '')
  const newJsonName = `${baseName}+${timestamp}.json`

  const ticketSettings = webposElements.value.map(elem => ({
    Code: elem.name || '',
    FontName: elem.fontName || '黑体',
    FontSize: elem.fontSize || 10,
    IsBold: elem.isBold || false,
    LocationX: Math.round(elem.x || 0),
    LocationY: Math.round(elem.y || 0),
    Width: Math.round(elem.width || 100),
    Height: Math.round(elem.height || 20),
    ValueFormat: elem.valueFormat || null,
    Type: elem.type === 'Image' ? 1 : 0,
    FixedValue: elem.text || ''
  }))

  const jsonContent = JSON.stringify({
    TicketPaperSetting: {
      Width: webposPageWidth.value,
      Height: webposPageHeight.value
    },
    TicketSettings: ticketSettings
  }, null, 2)

  downloadFile(newJsonName, jsonContent, 'application/json')
  ElMessage.success(`已保存: ${newJsonName}`)
}

const clearWebposEditor = () => {
  webposElements.value = []
  selectedWebposElementIdx.value = null
  webposPageWidth.value = 600
  webposPageHeight.value = 600
  webposScale.value = 1
  if (webposUploadRef.value) {
    webposUploadRef.value.clearFiles()
  }
}
</script>

<style scoped lang="scss">
.print-debug-view {
  max-width: 1400px;
  margin: 0 auto;

  .card-header {
    font-size: 18px;
    font-weight: bold;
  }

  .editor-container {
    .editor-toolbar {
      display: flex;
      gap: 12px;
      margin-bottom: 20px;
      padding: 12px;
      background: #f5f7fa;
      border-radius: 8px;
    }

    .editor-content {
      display: grid;
      grid-template-columns: 1fr 300px;
      gap: 20px;

      .canvas-area {
        background: #fafafa;
        border-radius: 8px;
        padding: 20px;
        min-height: 600px;
        overflow: auto;

        .empty-state {
          display: flex;
          align-items: center;
          justify-content: center;
          height: 100%;
        }

        .canvas-wrapper {
          display: inline-block;
          transform-origin: top left;
          margin: 20px;
        }

        .template-canvas {
          box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);

          &:focus {
            outline: none;
          }

          .canvas-element {
            user-select: none;

            &.selected {
              z-index: 100;
            }

            .element-text {
              font-size: 12px;
              color: #333;
              text-align: center;
              overflow: hidden;
              text-overflow: ellipsis;
              white-space: nowrap;
              padding: 0 4px;
            }

            .element-rect {
              width: 100%;
              height: 100%;
              background: #ffcc80;
            }

            .element-ellipse {
              width: 100%;
              height: 100%;
              background: #ce93d8;
              border-radius: 50%;
            }

            .element-border {
              width: 100%;
              height: 100%;
              background: #fff59d;
              border: 2px solid #fbc02d;
            }

            .element-line {
              width: 100%;
              height: 2px !important;
              background: #333;
            }

            .element-image {
              font-size: 20px;
            }

            .resize-handles {
              .handle {
                position: absolute;
                background: #409eff;
                border: 1px solid #fff;

                &.n, &.s {
                  width: 100%;
                  height: 6px;
                  left: 0;
                  cursor: ns-resize;
                }
                &.n { top: -3px; }
                &.s { bottom: -3px; }

                &.e, &.w {
                  width: 6px;
                  height: 100%;
                  top: 0;
                  cursor: ew-resize;
                }
                &.e { right: -3px; }
                &.w { left: -3px; }

                &.nw, &.ne, &.sw, &.se {
                  width: 10px;
                  height: 10px;
                  border-radius: 50%;
                }
                &.nw { top: -5px; left: -5px; cursor: nwse-resize; }
                &.ne { top: -5px; right: -5px; cursor: nesw-resize; }
                &.sw { bottom: -5px; left: -5px; cursor: nesw-resize; }
                &.se { bottom: -5px; right: -5px; cursor: nwse-resize; }
              }
            }
          }
        }
      }

      .properties-panel {
        background: white;
        border: 1px solid #e4e7ed;
        border-radius: 8px;
        padding: 16px;

        h4 {
          margin: 0 0 16px 0;
          font-size: 16px;
          color: #333;
        }

        .no-selection {
          color: #909399;
          text-align: center;
          padding: 20px;
        }

        .element-list {
          margin-top: 20px;
          border-top: 1px solid #ebeef5;
          padding-top: 16px;

          h5 {
            margin: 0 0 12px 0;
            font-size: 14px;
            color: #606266;
          }

          .element-item {
            padding: 8px 12px;
            margin-bottom: 8px;
            background: #f5f7fa;
            border-radius: 4px;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;

            &:hover {
              background: #ebeef5;
            }

            &.selected {
              background: #ecf5ff;
              border: 1px solid #409eff;
            }

            .elem-type {
              font-weight: 600;
              color: #409eff;
              font-size: 12px;
            }

            .elem-text {
              color: #606266;
              font-size: 12px;
              overflow: hidden;
              text-overflow: ellipsis;
              white-space: nowrap;
              max-width: 150px;
            }
          }
        }
      }
    }
  }
}
</style>