<template>
  <div class="sql-generator-view">
    <div class="container">
      <div class="header-section">
        <h1 class="main-title">SQL 脚本生成器</h1>
        <p class="subtitle">快速生成 License、付款、座位状态等业务 SQL 脚本</p>
      </div>

      <div class="main-content">
        <div class="left-panel">
          <div class="sql-type-selector">
            <h3>选择 SQL 类型</h3>
            <div class="type-cards">
              <div
                v-for="type in sqlTypes"
                :key="type.value"
                class="type-card"
                :class="{ active: selectedType === type.value }"
                @click="selectedType = type.value"
              >
                <div class="type-icon">{{ type.icon }}</div>
                <div class="type-info">
                  <h4>{{ type.label }}</h4>
                  <p>{{ type.description }}</p>
                </div>
              </div>
            </div>
          </div>

          <div class="form-section">
            <h3>填写信息</h3>

            <div v-if="selectedType === 'license' && licenseInputMode === 'form'" class="form-content">
              <div class="input-mode-switch">
                <el-radio-group v-model="licenseInputMode">
                  <el-radio-button label="form">表单输入</el-radio-button>
                  <el-radio-button label="text">粘贴文本</el-radio-button>
                </el-radio-group>
              </div>

              <div class="form-group">
                <label>影院名称 *</label>
                <el-input v-model="licenseForm.cinema_name" placeholder="例如: 长沙金逸电影放映有限公司北辰荟分公司" />
              </div>

              <el-divider content-position="left">License 信息</el-divider>

              <div class="form-group">
                <label>Licence Issue Date & Time *</label>
                <el-input v-model="licenseForm.licence_issue_date" placeholder="例如: 2025/09/28 16:48:18" />
              </div>

              <div class="form-group">
                <label>Licence Expiry Date *</label>
                <el-input v-model="licenseForm.licence_expiry_date" placeholder="例如: 2099/12/30" />
              </div>

              <div class="form-group">
                <label>Licence Number *</label>
                <el-input v-model="licenseForm.licence_number" placeholder="例如: 26008400229183" />
              </div>
            </div>

            <div v-if="selectedType === 'license' && licenseInputMode === 'text'" class="form-content">
              <div class="input-mode-switch">
                <el-radio-group v-model="licenseInputMode">
                  <el-radio-button label="form">表单输入</el-radio-button>
                  <el-radio-button label="text">粘贴文本</el-radio-button>
                </el-radio-group>
              </div>

              <div class="form-group">
                <label>粘贴 License 信息 *</label>
                <el-input
                  v-model="licenseText"
                  type="textarea"
                  :rows="12"
                  placeholder="请粘贴 License 信息，格式如下：

[License Details]
Cinema Complex Name=长沙金逸电影放映有限公司北辰荟分公司
Name Printed On Ticket=长沙金逸北辰荟店
Licence Issue Date & Time=2025/09/28 16:48:18
Licence Expiry Date=2099/12/30
Number Of Screens=9
Licence Number=26008400229183
Site Id = 13299"
                />
              </div>
              <div class="text-format-hint">
                <p>支持识别的字段：</p>
                <ul>
                  <li>Cinema Complex Name</li>
                  <li>Name Printed On Ticket</li>
                  <li>Licence Issue Date & Time</li>
                  <li>Licence Expiry Date</li>
                  <li>Number Of Screens</li>
                  <li>Licence Number</li>
                </ul>
              </div>
            </div>

            <div v-if="selectedType === 'seat'" class="form-content">
              <div class="seat-edit-form">
                <div class="form-header">
                  <h4>座位状态调整</h4>
                  <el-tag type="info">目标表: tblSession_Row_Allocation</el-tag>
                </div>

                <div class="form-group">
                  <label>场次 ID (Session_lngSessionId) *</label>
                  <el-input-number
                    v-model="seatForm.session_id"
                    :min="1"
                    placeholder="场次ID"
                    style="width: 100%"
                  />
                </div>

                <div class="seat-edit-row">
                  <div class="form-group">
                    <label>行号 (ScreenD_bytGridRowId)</label>
                    <el-input-number
                      v-model="seatForm.row_id"
                      :min="1"
                      :max="999"
                      placeholder="行号"
                      style="width: 100%"
                    />
                  </div>
                  <div class="form-group">
                    <label>列号 (ScreenD_bytGridColId)</label>
                    <el-input-number
                      v-model="seatForm.col_id"
                      :min="1"
                      :max="100"
                      placeholder="列号"
                      style="width: 100%"
                    />
                  </div>
                  <div class="form-group">
                    <label>状态值</label>
                    <el-select v-model="seatForm.status_value" placeholder="选择状态" style="width: 100%">
                      <el-option label="不可用 (0)" :value="0" />
                      <el-option label="可用 (1)" :value="1" />
                      <el-option label="边界 (33)" :value="33" />
                      <el-option label="已售 (65)" :value="65" />
                      <el-option label="锁定 (513)" :value="513" />
                      <el-option label="已预订 (545)" :value="545" />
                      <el-option label="已使用 (577)" :value="577" />
                    </el-select>
                  </div>
                  <div class="form-group btn-cell">
                    <el-button type="primary" @click="addSeatToList" :disabled="!seatForm.row_id || !seatForm.col_id">
                      添加
                    </el-button>
                  </div>
                </div>

                <div v-if="seatEditList.length > 0" class="seat-edit-list">
                  <div class="list-header">
                    <h5>已添加座位 ({{ seatEditList.length }} 个)</h5>
                    <el-button size="small" text type="danger" @click="clearSeatEditList">清空列表</el-button>
                  </div>
                  <el-table
                    :data="seatEditList"
                    size="small"
                    max-height="250"
                    style="width: 100%"
                  >
                    <el-table-column prop="sessionId" label="场次ID" width="100" align="center" />
                    <el-table-column prop="rowId" label="行号" width="80" align="center" />
                    <el-table-column prop="colId" label="列号" width="80" align="center" />
                    <el-table-column prop="statusValue" label="状态" width="100" align="center">
                      <template #default="{ row }">
                        <el-tag size="small" :type="getSeatStatusTagType(row.statusValue)">
                          {{ row.statusValue }} ({{ getSeatStatusDesc(row.statusValue) }})
                        </el-tag>
                      </template>
                    </el-table-column>
                    <el-table-column label="操作" width="80" align="center">
                      <template #default="{ $index }">
                        <el-button size="small" text type="danger" @click="removeSeatFromList($index)">
                          删除
                        </el-button>
                      </template>
                    </el-table-column>
                  </el-table>
                </div>

                <el-alert
                  title="说明"
                  type="info"
                  :closable="false"
                  style="margin-top: 15px"
                >
                  <template #default>
                    <p style="margin: 0; font-size: 13px;">
                      • 输入行号、列号和状态值，点击"添加"将座位添加到列表<br>
                      • 可添加多个座位，生成SQL时会合并成更少的语句<br>
                      • 同一行的座位会被合并到一条 UPDATE 语句中
                    </p>
                  </template>
                </el-alert>
              </div>
            </div>

            <div v-if="selectedType === 'session'" class="form-content">
              <div class="form-group">
                <label>场次 ID * (多个用逗号分隔)</label>
                <el-input
                  v-model="sessionForm.session_ids"
                  type="textarea"
                  :rows="3"
                  placeholder="例如: 123456, 123457, 123458"
                />
              </div>

              <div class="form-group">
                <label>场次状态 (Session_strStatus)</label>
                <el-select v-model="sessionForm.status" style="width: 100%" clearable placeholder="选择状态">
                  <el-option label="Open - 开放销售中 (O)" value="O" />
                  <el-option label="Closed - 未开放 (C)" value="C" />
                  <el-option label="Inactive - 无效场次 (I)" value="I" />
                  <el-option label="Imported - 导入场次 (M)" value="M" />
                  <el-option label="Planned - 计划中 (P)" value="P" />
                  <el-option label="Temp Unavailable - 临时不可用 (U)" value="U" />
                  <el-option label="取消场次 (X)" value="X" />
                </el-select>
              </div>

              <div class="form-group">
                <label>售完标记 (Session_strStopSales)</label>
                <el-select v-model="sessionForm.stop_sales" style="width: 100%" clearable placeholder="售完标记">
                  <el-option label="正常销售 (N)" value="N" />
                  <el-option label="停止销售 (Y)" value="Y" />
                  <el-option label="售完 (S)" value="S" />
                </el-select>
              </div>

              <div class="form-group">
                <label>渠道调整 (Session_strSalesChannels)</label>
                <el-input v-model="sessionForm.sales_channels" placeholder="例如: WEB,KIOSK,POS" />
              </div>

              <div class="form-group">
                <label>特征调整 (Session_strAttributes)</label>
                <el-input v-model="sessionForm.attributes" placeholder="例如: 优先,会员专享" />
              </div>

              <div class="form-group">
                <label>价格卡 (PriceCard_strCode)</label>
                <el-input v-model="sessionForm.price_card" placeholder="例如: STANDARD, VIP" />
              </div>
            </div>

            <div v-if="selectedType === 'seatmap'" class="form-content">
              <div class="seatmap-container">
                <div class="seatmap-header">
                  <h4>座位图调整工具</h4>
                  <el-tag type="info">目标表: tblSession_Row_Allocation</el-tag>
                </div>

                <div v-if="hasMultiSession" class="form-group">
                  <label>场次切换 (共 {{ seatMapSessions.length }} 个场次,可分别框选同一行号的不同座位)</label>
                  <div class="session-chips">
                    <el-chip
                      v-for="sid in seatMapSessions"
                      :key="sid"
                      :type="activeSessionId === sid ? 'primary' : 'info'"
                      :effect="activeSessionId === sid ? 'dark' : 'plain'"
                      class="session-chip"
                      @click="activeSessionId = sid"
                    >
                      Session {{ sid }}
                    </el-chip>
                  </div>
                </div>

                <div v-else class="form-group">
                  <label>场次 ID (Session_lngSessionId)</label>
                  <el-input-number
                    v-model="seatMapForm.session_id"
                    :min="1"
                    placeholder="场次ID"
                    style="width: 100%"
                  />
                </div>

                <div class="seatmap-upload">
                  <el-upload
                    class="seatmap-uploader"
                    drag
                    action="#"
                    :auto-upload="false"
                    :on-change="handleSeatMapFileChange"
                    :file-list="seatMapFileList"
                    accept=".xlsx"
                  >
                    <el-icon class="el-icon--upload"><upload-filled /></el-icon>
                    <div class="el-upload__text">
                      拖拽Excel文件到此处或<em>点击上传</em>
                    </div>
                    <template #tip>
                      <div class="el-upload__tip">
                        支持 .xlsx 格式的座位图文件
                      </div>
                    </template>
                  </el-upload>
                </div>

                <div v-if="seatMapData.length > 0" class="seatmap-preview">
                  <div class="preview-header">
                    <span>座位图预览（拖动框选座位，横向滚动查看全部座位）</span>
                    <el-button size="small" @click="clearSeatMapData">清空数据</el-button>
                  </div>

                  <div
                    class="seatmap-table-wrapper"
                    :style="seatMapWrapperStyle"
                    @mousedown="startSelection"
                  >
                    <table class="seatmap-table" :style="seatMapTableStyle">
                      <colgroup>
                        <col :style="{ width: ROW_INDEX_COL_WIDTH + 'px' }" />
                        <col
                          v-for="col in seatMapColumns"
                          :key="col"
                          :style="{ width: SEAT_COL_WIDTH + 'px' }"
                        />
                      </colgroup>
                      <thead>
                        <tr>
                          <th>行</th>
                          <th v-for="col in seatMapColumns" :key="col">
                            {{ col.replace('SessionRA_intSeatStatus', 'S') }}
                          </th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="vr in visibleRows" :key="vr.rawIdx">
                          <td class="row-index">{{ vr.row.ScreenD_bytGridRowId }}</td>
                          <td
                            v-for="col in seatMapColumns"
                            :key="col"
                            class="seat-cell"
                            :class="[
                              getSeatClass(vr.row[col]),
                              getSeatBatchClass(vr.rawIdx, col),
                              isSeatModified(vr.row.ScreenD_bytGridRowId, seatMapColumns.indexOf(col) + 1) ? 'seat-modified' : ''
                            ]"
                            :data-row-idx="vr.rawIdx"
                            :data-col-name="col"
                            :style="getSeatCellStyle(vr.rawIdx, col, vr.row[col])"
                          >
                            {{ vr.row[col] }}
                          </td>
                        </tr>
                      </tbody>
                    </table>
                    <div
                      v-show="isSelecting"
                      class="selection-rect"
                      :style="selectionStyle"
                    ></div>
                  </div>

                  <div class="seatmap-legend">
                    <span class="legend-item"><span class="color-box" style="background:#90EE90"></span>可用(1)</span>
                    <span class="legend-item"><span class="color-box" style="background:#FF6347"></span>已售(65)</span>
                    <span class="legend-item"><span class="color-box" style="background:#FFD700"></span>边界(33)</span>
                    <span class="legend-item"><span class="color-box" style="background:#CCCCCC"></span>不可用(0)</span>
                    <span class="legend-item"><span class="color-box" style="background:#FF69B4"></span>已选中</span>
                  </div>

                  <div class="seatmap-selection">
                    <div class="selection-info">
                      <el-tag>共选中 {{ totalSelectedCount }} 个座位</el-tag>
                      <span class="hint">点击批次卡片设为活动批次,然后框选或单击加入该批次</span>
                    </div>

                    <div class="batch-list">
                      <div
                        v-for="batch in batches"
                        :key="batch.id"
                        class="batch-card"
                        :class="{
                          active: batch.id === activeBatchId,
                          invalid: batch.seats.length > 0 && (batch.status === null || batch.status === undefined || Number.isNaN(batch.status))
                        }"
                        :style="{ borderColor: batch.color }"
                        @click="activeBatchId = batch.id"
                      >
                        <div class="batch-header">
                          <span class="batch-color-dot" :style="{ background: batch.color }"></span>
                          <el-input
                            v-model="batch.name"
                            size="small"
                            class="batch-name-input"
                            @click.stop
                          />
                          <el-button
                            size="small"
                            link
                            type="danger"
                            @click.stop="removeBatch(batch.id)"
                            :disabled="batches.length <= 1"
                          >
                            ×
                          </el-button>
                        </div>
                        <div v-if="batchSessions(batch).length > 1" class="batch-sessions-hint">
                          📅 跨 {{ batchSessions(batch).length }} 个场次: {{ batchSessions(batch).join(', ') }}
                        </div>
                        <div class="batch-meta">
                          <span class="batch-count">{{ batch.seats.length }} 个座位</span>
                          <div class="batch-status" @click.stop>
                            <el-input-number
                              v-model="batch.status"
                              :min="0"
                              :max="999"
                              :step="1"
                              size="small"
                              style="width: 110px"
                              placeholder="状态值"
                              @change="(v: any) => onBatchStatusChange(batch, v)"
                            />
                          </div>
                        </div>
                      </div>
                      <el-button
                        size="small"
                        type="primary"
                        plain
                        @click="addBatch"
                        class="add-batch-btn"
                      >
                        + 添加批次
                      </el-button>
                    </div>

                    <div class="selection-actions">
                      <el-button size="small" @click="selectAllSeats">全选到当前批次</el-button>
                      <el-button size="small" @click="clearSelection">清空选择</el-button>
                      <el-button type="primary" size="small" @click="applyStatusChange">应用修改</el-button>
                    </div>
                  </div>

                  <div v-if="modifiedSeatsList.length > 0" class="modified-seats-list">
                    <div class="list-header">
                      <h5>已修改座位列表 ({{ modifiedSeatsList.length }} 个)</h5>
                      <el-button size="small" text type="danger" @click="clearModifiedList">清空列表</el-button>
                    </div>
                    <div class="seat-list-wrapper">
                      <el-table
                        :data="modifiedSeatsList"
                        size="small"
                        max-height="200"
                        style="width: 100%"
                      >
                        <el-table-column prop="rowId" label="行号" width="80" align="center" />
                        <el-table-column prop="colId" label="列号" width="80" align="center" />
                        <el-table-column prop="sessionId" label="场次" width="100" align="center">
                          <template #default="{ row }">
                            <el-tag size="small" type="warning">Session {{ row.sessionId }}</el-tag>
                          </template>
                        </el-table-column>
                        <el-table-column label="批次" width="120" align="center">
                          <template #default="{ row }">
                            <el-tag
                              size="small"
                              :style="{ backgroundColor: row.batchColor, color: '#fff', borderColor: row.batchColor }"
                            >
                              {{ row.batchName }}
                            </el-tag>
                          </template>
                        </el-table-column>
                        <el-table-column prop="oldValue" label="原状态" width="80" align="center">
                          <template #default="{ row }">
                            <el-tag size="small" :type="getStatusTagType(row.oldValue)">{{ row.oldValue }}</el-tag>
                          </template>
                        </el-table-column>
                        <el-table-column prop="newValue" label="新状态" width="80" align="center">
                          <template #default="{ row }">
                            <el-tag size="small" type="success">{{ row.newValue }}</el-tag>
                          </template>
                        </el-table-column>
                        <el-table-column prop="statusDesc" label="状态说明" />
                      </el-table>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div v-if="selectedType === 'custom'" class="form-content">
              <div class="script-toolbar">
                <el-input
                  v-model="customScriptName"
                  placeholder="脚本名称(可选,用于保存)"
                  class="script-name-input"
                  clearable
                />
                <el-button size="small" type="success" @click="handleSaveScript">保存脚本</el-button>
                <el-upload
                  :auto-upload="false"
                  :show-file-list="false"
                  accept=".sql,.md"
                  :on-change="handleLoadScript"
                >
                  <el-button size="small">加载脚本</el-button>
                </el-upload>
              </div>

              <div class="form-group">
                <label>脚本模板 * <span class="label-hint" v-pre>(使用 {{参数名}} 引用参数)</span></label>
                <el-input
                  v-model="customScript"
                  type="textarea"
                  :rows="10"
                  placeholder="示例: UPDATE tblSession_Row_Allocation SET SessionRA_intSeatStatus01 = {{status}} WHERE Session_lngSessionId = {{session_id}} AND ScreenD_bytGridRowId = {{row_id}};"
                />
                <div class="param-hints">
                  <span v-if="undefinedParamNames.length" class="hint-error">
                    未定义参数: {{ undefinedParamNames.join(', ') }}
                  </span>
                  <span v-if="unusedParamNames.length" class="hint-warn">
                    未使用参数: {{ unusedParamNames.join(', ') }}
                  </span>
                </div>
              </div>

              <div class="form-group">
                <label>参数区 (共 {{ customParamRows.length }} 个)</label>
                <div class="param-toolbar">
                  <el-button size="small" type="primary" @click="addParamRow">＋ 增加参数</el-button>
                  <el-button size="small" :disabled="customParamRows.length === 0" @click="removeLastParamRow">
                    － 减少参数
                  </el-button>
                  <span v-if="excelRows.length" class="param-source-hint">
                    已从 Excel 导入 {{ excelRows.length }} 行, 将批量生成 {{ excelRows.length }} 条 SQL
                  </span>
                  <el-button v-if="excelRows.length" size="small" link type="warning" @click="clearExcelRows">
                    清除导入
                  </el-button>
                </div>

                <div class="param-row" v-for="(p, idx) in customParamRows" :key="idx">
                  <el-input v-model="p.name" placeholder="参数名" class="param-name" />
                  <el-select v-model="p.type" class="param-type">
                    <el-option label="字符串" value="string" />
                    <el-option label="数字" value="number" />
                    <el-option label="日期" value="date" />
                    <el-option label="标识符" value="identifier" />
                  </el-select>
                  <el-input v-model="p.value" placeholder="参数值" class="param-value" />
                </div>
                <div v-if="customParamRows.length === 0" class="param-empty">
                  暂无参数, 点击"＋ 增加参数"添加
                </div>
              </div>

              <div class="form-group">
                <label>从 Excel 导入参数 (首行为参数名, 每行一组值)</label>
                <el-upload
                  :auto-upload="false"
                  :show-file-list="true"
                  :file-list="paramFileList"
                  :limit="1"
                  accept=".xlsx,.xlsm"
                  :on-change="handleParamExcelChange"
                  :on-remove="handleParamFileRemove"
                >
                  <el-button size="small">选择 Excel 文件</el-button>
                  <template #tip>
                    <div class="upload-tip">仅支持 .xlsx, 导入后每行生成一条 SQL</div>
                  </template>
                </el-upload>
              </div>
            </div>
          </div>

          <div class="action-section">
            <el-button type="primary" size="large" @click="generateSql" :loading="loading">
              生成 SQL
            </el-button>
            <el-button size="large" @click="validateSql" :disabled="!generatedSql">
              AI 校验
            </el-button>
            <el-button size="large" @click="resetForm">
              重置
            </el-button>
          </div>
        </div>

        <div class="right-panel">
          <div class="result-section">
            <div class="result-header">
              <h3>生成的 SQL</h3>
              <div class="result-actions">
                <el-button size="small" @click="copyToClipboard" :disabled="!generatedSql">
                  复制
                </el-button>
                <el-button size="small" type="primary" @click="downloadSql" :disabled="!generatedSql">
                  下载
                </el-button>
              </div>
            </div>

            <div v-if="generatedSql" class="sql-content">
              <pre>{{ generatedSql }}</pre>
            </div>
            <div v-else class="empty-result">
              <p>生成的 SQL 将显示在这里</p>
            </div>
          </div>

          <div v-if="validationResult" class="validation-section">
            <h4>校验结果</h4>
            <el-alert
              :title="validationResult.isValid ? '语法正确' : '存在风险'"
              :type="validationResult.isValid ? 'success' : 'warning'"
              :closable="false"
            >
              <template #default>
                <ul>
                  <li v-for="(suggestion, index) in validationResult.suggestions" :key="index">
                    {{ suggestion }}
                  </li>
                </ul>
              </template>
            </el-alert>
          </div>
        </div>
      </div>
    </div>

    <el-dialog v-model="saveDialogVisible" title="保存脚本" width="420px">
      <el-form label-width="80px">
        <el-form-item label="脚本名称">
          <el-input v-model="customScriptName" placeholder="未命名脚本" />
        </el-form-item>
        <el-form-item label="文件格式">
          <el-radio-group v-model="saveFormat">
            <el-radio value="sql">.sql (SQL 脚本)</el-radio>
            <el-radio value="md">.md (Markdown)</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="保存内容">
          <div class="save-preview">
            <div>SQL 脚本: {{ customScript.length }} 字符</div>
            <div>参数定义: {{ customParamRows.filter(p => p.name.trim()).length }} 个</div>
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="saveDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmSaveScript">下载</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import axios from 'axios'

const API_BASE = '/api/v1/sql'

const selectedType = ref('license')
const licenseInputMode = ref('form')
const licenseText = ref('')
const loading = ref(false)
const generatedSql = ref('')
const validationResult = ref<any>(null)

const sqlTypes = [
  {
    value: 'license',
    label: 'License 生成',
    icon: '🔑',
    description: '生成 License 创建、更新及相关日志 SQL'
  },
  {
    value: 'session',
    label: '场次状态变更',
    icon: '🎬',
    description: '批量修改场次状态、渠道、特征等信息'
  },
  {
    value: 'seat',
    label: '座位状态',
    icon: '💺',
    description: '更新座位状态及使用记录 SQL'
  },
  {
    value: 'seatmap',
    label: '座位图调整',
    icon: '🪑',
    description: 'Excel座位图导入，批量修改座位状态'
  },
  {
    value: 'custom',
    label: '自定义脚本',
    icon: '⚙️',
    description: '自定义 SELECT/INSERT/UPDATE/DELETE SQL'
  }
]

const licenseForm = reactive({
  cinema_name: '',
  licence_issue_date: '',
  licence_expiry_date: '',
  licence_number: ''
})

const paymentForm = reactive({
  payment_type: 'create',
  order_id: '',
  user_id: '',
  amount: 0,
  payment_method: 'alipay',
  transaction_no: '',
  status: 'completed',
  remarks: ''
})

const seatForm = reactive({
  session_id: null as number | null,
  row_id: null as number | null,
  col_id: null as number | null,
  status_value: null as number | null
})

const seatEditList = ref<Array<{
  sessionId: number
  rowId: number
  colId: number
  statusValue: number
}>>([])

interface CustomParam {
  name: string
  type: string
  value: string
}

const customScript = ref('')
const customScriptName = ref('')
const customParamRows = ref<CustomParam[]>([])
const excelRows = ref<Array<Record<string, any>>>([])
const paramFileList = ref<any[]>([])
const saveDialogVisible = ref(false)
const saveFormat = ref<'sql' | 'md'>('sql')

const definedParamNames = computed(() =>
  customParamRows.value.map(p => p.name.trim()).filter(Boolean)
)

const usedParamNames = computed(() => {
  const found: string[] = []
  const re = /\{\{\s*([^{}\s]+)\s*\}\}/g
  let m: RegExpExecArray | null
  while ((m = re.exec(customScript.value)) !== null) {
    if (!found.includes(m[1])) found.push(m[1])
  }
  return found
})

const undefinedParamNames = computed(() =>
  usedParamNames.value.filter(n => !definedParamNames.value.includes(n))
)

const unusedParamNames = computed(() =>
  definedParamNames.value.filter(n => !usedParamNames.value.includes(n))
)

const addParamRow = () => {
  customParamRows.value.push({ name: '', type: 'string', value: '' })
}

const removeLastParamRow = () => {
  if (customParamRows.value.length > 0) customParamRows.value.pop()
}

const inferParamType = (value: any): string => {
  if (typeof value === 'number') return 'number'
  if (value == null) return 'string'
  const text = String(value).trim()
  if (/^-?\d+(\.\d+)?$/.test(text)) return 'number'
  if (/^\d{4}-\d{2}-\d{2}$/.test(text)) return 'date'
  return 'string'
}

const clearExcelRows = () => {
  excelRows.value = []
  paramFileList.value = []
  ElMessage.info('已清除 Excel 导入数据')
}

const handleParamFileRemove = () => {
  paramFileList.value = []
  excelRows.value = []
}

// ============ 脚本保存/加载 ============

const downloadTextFile = (filename: string, content: string, mime: string) => {
  const blob = new Blob(['\ufeff' + content], { type: mime })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

const buildSqlFile = (name: string, now: string, script: string, params: CustomParam[]): string => {
  const lines = [
    '-- ==========================================',
    '-- MyTeamTools 自定义脚本',
    `-- 名称: ${name}`,
    `-- 保存时间: ${now}`,
    '-- =========================================='
  ]
  for (const p of params) {
    lines.push(`-- @param name=${p.name} type=${p.type} value=${p.value ?? ''}`)
  }
  lines.push('-- ==========================================')
  lines.push('')
  lines.push(script)
  return lines.join('\n')
}

const buildMdFile = (name: string, now: string, script: string, params: CustomParam[]): string => {
  const lines = [
    `# ${name}`,
    '',
    `> 保存时间: ${now}`,
    '',
    '## 参数定义',
    '',
    '| 参数名 | 类型 | 默认值 |',
    '|--------|------|--------|'
  ]
  if (params.length === 0) {
    lines.push('| （无参数） | - | - |')
  } else {
    for (const p of params) {
      const v = (p.value ?? '').replace(/\|/g, '\\|')
      lines.push(`| ${p.name} | ${p.type} | ${v} |`)
    }
  }
  lines.push('')
  lines.push('## SQL 脚本')
  lines.push('')
  lines.push('```sql')
  lines.push(script)
  lines.push('```')
  lines.push('')
  return lines.join('\n')
}

const handleSaveScript = () => {
  if (!customScript.value.trim()) {
    ElMessage.warning('脚本内容为空,无法保存')
    return
  }
  saveDialogVisible.value = true
}

const confirmSaveScript = () => {
  const name = customScriptName.value.trim() || 'custom-script'
  const safeName = name.replace(/[\\/:*?"<>|]/g, '_')
  const now = new Date().toLocaleString('zh-CN', { hour12: false })
  const params = customParamRows.value.filter(p => p.name.trim())

  let content: string
  let ext: string
  let mime: string

  if (saveFormat.value === 'sql') {
    content = buildSqlFile(name, now, customScript.value, params)
    ext = 'sql'
    mime = 'text/plain;charset=utf-8'
  } else {
    content = buildMdFile(name, now, customScript.value, params)
    ext = 'md'
    mime = 'text/markdown;charset=utf-8'
  }

  downloadTextFile(`${safeName}.${ext}`, content, mime)
  saveDialogVisible.value = false
  ElMessage.success(`已下载 ${safeName}.${ext}`)
}

const parseSqlFile = (text: string): { name: string; params: CustomParam[]; script: string } => {
  const lines = text.split(/\r?\n/)
  const params: CustomParam[] = []
  let name = ''
  let scriptStartIdx = 0

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i]
    const nameMatch = line.match(/^--\s*名称:\s*(.+?)\s*$/)
    if (nameMatch) {
      name = nameMatch[1]
      continue
    }
    const paramMatch = line.match(/^--\s*@param\s+name=(\S+)\s+type=(\S+)\s+value=(.*)$/)
    if (paramMatch) {
      params.push({ name: paramMatch[1], type: paramMatch[2], value: paramMatch[3] })
      continue
    }
    if (line.trim() !== '' && !line.trim().startsWith('--')) {
      scriptStartIdx = i
      break
    }
  }

  const script = lines.slice(scriptStartIdx).join('\n').trim()
  return { name, params, script }
}

const parseMdFile = (text: string): { name: string; params: CustomParam[]; script: string } => {
  const nameMatch = text.match(/^#\s+(.+?)\s*$/m)
  const name = nameMatch ? nameMatch[1] : ''

  const params: CustomParam[] = []
  // 先把转义的 \| 占位,避免被当成表格列分隔符
  const PIPE = '\u0001'
  const protectedText = text.replace(/\\\|/g, PIPE)
  const paramRowRe = /^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*$/gm
  let m: RegExpExecArray | null
  while ((m = paramRowRe.exec(protectedText)) !== null) {
    const n = m[1].trim().replace(/\u0001/g, '|')
    const t = m[2].trim()
    const v = m[3].trim().replace(/\u0001/g, '|')
    if (n === '参数名' || n.startsWith('--') || n === '（无参数）') continue
    params.push({ name: n, type: t, value: v })
  }

  const sqlMatch = text.match(/```sql\s*\n([\s\S]*?)```/)
  const script = sqlMatch ? sqlMatch[1].trim() : ''

  return { name, params, script }
}

const handleLoadScript = async (file: any) => {
  if (!file?.raw) return
  const filename: string = file.name || ''
  const ext = filename.split('.').pop()?.toLowerCase()
  if (ext !== 'sql' && ext !== 'md') {
    ElMessage.error('仅支持 .sql 或 .md 文件')
    return
  }

  let text: string
  try {
    text = await file.raw.text()
  } catch (e: any) {
    ElMessage.error('读取文件失败: ' + (e?.message || ''))
    return
  }

  let result: { name: string; params: CustomParam[]; script: string }
  try {
    result = ext === 'sql' ? parseSqlFile(text) : parseMdFile(text)
  } catch (e: any) {
    ElMessage.error('文件解析失败: ' + (e?.message || ''))
    return
  }

  if (!result.script) {
    ElMessage.warning('未在文件中解析到 SQL 脚本内容')
    return
  }

  customScriptName.value = result.name
  customScript.value = result.script
  customParamRows.value = result.params
  excelRows.value = []
  paramFileList.value = []

  ElMessage.success(
    `已加载脚本"${result.name || filename}", ${result.params.length} 个参数`
  )
}

const sessionForm = reactive({
  session_ids: '',
  status: '',
  stop_sales: '',
  sales_channels: '',
  attributes: '',
  price_card: ''
})

const seatMapForm = reactive({
  session_id: null as number | null
})

const seatMapFileList = ref<any[]>([])
const seatMapData = ref<any[]>([])
const seatMapColumns = ref<string[]>([])
const seatMapSessions = ref<number[]>([])
const activeSessionId = ref<number | null>(null)

const hasMultiSession = computed(() => seatMapSessions.value.length > 1)

const visibleRows = computed<VisibleRow[]>(() => {
  if (!seatMapData.value.length) return []
  return seatMapData.value
    .map((row, rawIdx) => ({
      rawIdx,
      row,
      sessionId: row?.Session_lngSessionId
    }))
    .filter(item => !hasMultiSession.value || item.sessionId === activeSessionId.value)
})

// 座位图预览列宽（像素）：固定列宽，避免 3 位数字状态值显示拥挤
const ROW_INDEX_COL_WIDTH = 52
const SEAT_COL_WIDTH = 40
// 首屏固定可见的座位列数；超出部分通过横向滚动条查看
const DEFAULT_VISIBLE_SEAT_COLUMNS = 35
const seatMapTableStyle = computed(() => {
  // 每列固定像素宽：列少时 min-width:100% 让表格铺满容器不空旷；
  // 列多时总宽超过容器，保持列宽不变，通过横向滚动查看全部座位
  const totalWidth = ROW_INDEX_COL_WIDTH + seatMapColumns.value.length * SEAT_COL_WIDTH
  return {
    width: `${totalWidth}px`,
    minWidth: '100%'
  }
})
const seatMapWrapperStyle = computed(() => {
  // 限制首屏可见宽度 = 行号列 + 35 个座位列；列更多时表格超出此宽度，触发横向滚动
  const visibleWidth = ROW_INDEX_COL_WIDTH + DEFAULT_VISIBLE_SEAT_COLUMNS * SEAT_COL_WIDTH
  return {
    maxWidth: `${visibleWidth}px`
  }
})

interface SeatBatch {
  id: string
  name: string
  status: number
  statusDesc: string
  color: string
  seats: Array<{ rowIdx: number; col: string; sessionId?: number }>
}

interface VisibleRow {
  rawIdx: number
  row: any
  sessionId: number
}

const BATCH_PALETTE = ['#409EFF', '#F56C6C', '#67C23A', '#E6A23C', '#909399', '#9c27b0', '#00bcd4']

const batches = ref<SeatBatch[]>([
  { id: 'b1', name: '普通座', status: 65, statusDesc: '已售', color: BATCH_PALETTE[0], seats: [] },
  { id: 'b2', name: '情侣座', status: 0, statusDesc: '不可用', color: BATCH_PALETTE[1], seats: [] }
])
const activeBatchId = ref('b1')

const modifiedSeats = ref<Map<string, any>>(new Map())
const modifiedSeatsList = ref<Array<{
  rowId: number
  colId: number
  oldValue: number
  newValue: number
  statusDesc: string
  colName: string
  batchId: string
  batchName: string
  batchColor: string
}>>([])

// 框选状态
const isSelecting = ref(false)
const selectionRect = reactive({ x1: 0, y1: 0, x2: 0, y2: 0 })
let dragStartInfo: { wrapper: HTMLElement; x: number; y: number; isDragging: boolean } | null = null
const SELECTION_THRESHOLD = 4  // px, 超过该阈值视为拖拽框选

const wrapperLocalPoint = (e: MouseEvent, wrapper: HTMLElement) => {
  const rect = wrapper.getBoundingClientRect()
  return {
    x: e.clientX - rect.left + wrapper.scrollLeft,
    y: e.clientY - rect.top + wrapper.scrollTop
  }
}

const getCellInfo = (target: EventTarget | null): { rowIdx: number; col: string } | null => {
  const el = target as HTMLElement | null
  if (!el) return null
  const cell = el.closest('.seat-cell') as HTMLElement | null
  if (!cell) return null
  const rowIdx = parseInt(cell.dataset.rowIdx ?? '-1', 10)
  const col = cell.dataset.colName ?? ''
  if (rowIdx < 0 || !col) return null
  return { rowIdx, col }
}

const onDragMove = (e: MouseEvent) => {
  if (!dragStartInfo) return
  const pt = wrapperLocalPoint(e, dragStartInfo.wrapper)

  if (!dragStartInfo.isDragging) {
    if (Math.abs(pt.x - dragStartInfo.x) < SELECTION_THRESHOLD &&
        Math.abs(pt.y - dragStartInfo.y) < SELECTION_THRESHOLD) {
      return
    }
    dragStartInfo.isDragging = true
    isSelecting.value = true
  }

  selectionRect.x2 = pt.x
  selectionRect.y2 = pt.y
}

const onDragEnd = (e: MouseEvent) => {
  document.removeEventListener('mousemove', onDragMove)
  document.removeEventListener('mouseup', onDragEnd)
  if (!dragStartInfo) return

  const wrapper = dragStartInfo.wrapper

  if (!dragStartInfo.isDragging) {
    // 单击切换
    const info = getCellInfo(e.target)
    if (info) {
      toggleSeatInActiveBatch(info.rowIdx, info.col)
    }
  } else {
    // 框选:取单元格中心点判断(避免选到只是擦边的 cell)
    const x1 = Math.min(selectionRect.x1, selectionRect.x2)
    const x2 = Math.max(selectionRect.x1, selectionRect.x2)
    const y1 = Math.min(selectionRect.y1, selectionRect.y2)
    const y2 = Math.max(selectionRect.y1, selectionRect.y2)
    const wRect = wrapper.getBoundingClientRect()
    const sLeft = wrapper.scrollLeft
    const sTop = wrapper.scrollTop

    const cells = wrapper.querySelectorAll<HTMLElement>('.seat-cell')
    cells.forEach(cell => {
      const cRect = cell.getBoundingClientRect()
      // 单元格中心点(转换为 wrapper 内容坐标)
      const cx = cRect.left - wRect.left + sLeft + cRect.width / 2
      const cy = cRect.top - wRect.top + sTop + cRect.height / 2

      if (cx >= x1 && cx <= x2 && cy >= y1 && cy <= y2) {
        const rowIdx = parseInt(cell.dataset.rowIdx ?? '-1', 10)
        const col = cell.dataset.colName ?? ''
        if (rowIdx < 0 || !col) return
        addSeatToActiveBatch(rowIdx, col)
      }
    })
  }

  isSelecting.value = false
  dragStartInfo = null
}

const startSelection = (e: MouseEvent) => {
  if (e.button !== 0) return
  const wrapper = e.currentTarget as HTMLElement
  const pt = wrapperLocalPoint(e, wrapper)

  dragStartInfo = { wrapper, x: pt.x, y: pt.y, isDragging: false }
  selectionRect.x1 = selectionRect.x2 = pt.x
  selectionRect.y1 = selectionRect.y2 = pt.y
  isSelecting.value = false

  // 用 document 级监听,避免鼠标移出 wrapper 时事件丢失
  document.addEventListener('mousemove', onDragMove)
  document.addEventListener('mouseup', onDragEnd)
}

const generateSql = async () => {
  loading.value = true
  generatedSql.value = ''
  validationResult.value = null

  try {
    let requestData: any = {}
    let endpoint = ''

    if (selectedType.value === 'license') {
      if (licenseInputMode.value === 'text' && licenseText.value.trim()) {
        endpoint = '/parse-license-text'
        requestData = { license_text: licenseText.value }
      } else {
        endpoint = '/generate-license'
        requestData = { ...licenseForm }
      }
    } else if (selectedType.value === 'session') {
      endpoint = '/update-session'
      requestData = { ...sessionForm }
    } else if (selectedType.value === 'seat') {
      if (seatEditList.value.length === 0) {
        ElMessage.warning('请先添加座位')
        loading.value = false
        return
      }
      endpoint = '/update-seat-status'
      requestData = { seats: seatEditList.value }
    } else if (selectedType.value === 'seatmap') {
      if (modifiedSeatsList.value.length === 0) {
        const filledBatches = batches.value.filter(b => b.seats.length > 0)
        const emptyStatusBatches = filledBatches
          .filter(b => b.status === null || b.status === undefined || Number.isNaN(b.status))
          .map(b => b.name)

        if (emptyStatusBatches.length > 0) {
          ElMessage.error(
            `批次 [${emptyStatusBatches.join(', ')}] 状态值为空,无法生成 SQL。` +
            `请在该批次卡片中输入有效状态值后,再次点击"应用修改"。`
          )
        } else if (filledBatches.length > 0) {
          ElMessage.warning('请先点击"应用修改"将批次中的座位加入列表,然后再生成 SQL')
        } else {
          ElMessage.warning('请先在座位图中框选或单击座位加入批次,设置状态值后点击"应用修改",再生成 SQL')
        }
        loading.value = false
        return
      }

      const sids = [...new Set(modifiedSeatsList.value.map(s => s.sessionId))].filter(Boolean)
      const excelSessionId = seatMapData.value[0]?.Session_lngSessionId
      const sessionId = seatMapForm.session_id || excelSessionId

      endpoint = '/generate-seatmap-sql'
      requestData = {
        modified_seats: modifiedSeatsList.value,
        session_id: sessionId,
        session_ids: sids
      }
      console.log('[Seatmap Generate] sessions:', sids, 'count:', modifiedSeatsList.value.length)
    } else if (selectedType.value === 'custom') {
      if (!customScript.value.trim()) {
        ElMessage.warning('请输入脚本模板')
        loading.value = false
        return
      }
      if (undefinedParamNames.value.length > 0) {
        ElMessage.error(`脚本引用了未定义的参数: ${undefinedParamNames.value.join(', ')}`)
        loading.value = false
        return
      }
      if (definedParamNames.value.length === 0) {
        ElMessage.warning('请先在参数区定义参数')
        loading.value = false
        return
      }

      endpoint = '/generate-custom'
      requestData = {
        script: customScript.value,
        params: customParamRows.value
          .filter(p => p.name.trim())
          .map(p => ({ name: p.name.trim(), type: p.type, value: p.value })),
        rows: excelRows.value
      }
    }

    const response = await axios.post(`${API_BASE}${endpoint}`, requestData)

    // 调试日志:F12 Console 查看
    console.log('[GenerateSQL]', selectedType.value,
      'req:', endpoint,
      'modifiedSeatsList len:', modifiedSeatsList.value.length,
      'session_id:', requestData.session_id)
    console.log('[GenerateSQL] response:', response.data)

    if (response.data.success) {
      const sql = response.data.result?.sql || ''
      generatedSql.value = sql
      console.log('[GenerateSQL] generatedSql length:', sql.length)
      if (sql) {
        ElMessage.success('SQL 生成成功')
      } else {
        ElMessage.warning('后端返回了 success=true 但 SQL 为空,请查看 Console')
      }
    } else {
      const errMsg = response.data.error || '生成失败'
      console.error('[GenerateSQL] backend returned success=false:', errMsg)
      ElMessage.error(errMsg)
    }
  } catch (error: any) {
    console.error('[GenerateSQL] axios error:', error?.response?.data || error?.message, error)
    ElMessage.error(
      `请求失败: ${error?.response?.data?.detail || error?.message || '请检查服务'}` +
      ' (按 F12 查看 Console 详情)'
    )
  } finally {
    loading.value = false
  }
}

const validateSql = async () => {
  if (!generatedSql.value) {
    ElMessage.warning('请先生成 SQL')
    return
  }

  try {
    const response = await axios.post(`${API_BASE}/validate`, {
      sql: generatedSql.value
    })

    if (response.data.success) {
      validationResult.value = response.data.result
    }
  } catch (error: any) {
    console.error('Validate SQL error:', error)
    ElMessage.error('校验失败')
  }
}

const copyToClipboard = () => {
  if (!generatedSql.value) return

  navigator.clipboard.writeText(generatedSql.value)
    .then(() => {
      ElMessage.success('已复制到剪贴板')
    })
    .catch(() => {
      ElMessage.error('复制失败')
    })
}

const downloadSql = () => {
  if (!generatedSql.value) return

  const blob = new Blob([generatedSql.value], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `generated_${selectedType.value}_${Date.now()}.sql`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)

  ElMessage.success('文件已下载')
}

const resetForm = () => {
  generatedSql.value = ''
  validationResult.value = null
  licenseInputMode.value = 'form'
  licenseText.value = ''

  Object.assign(licenseForm, {
    cinema_name: '',
    licence_issue_date: '',
    licence_expiry_date: '',
    licence_number: ''
  })

  Object.assign(paymentForm, {
    payment_type: 'create',
    order_id: '',
    user_id: '',
    amount: 0,
    payment_method: 'alipay',
    transaction_no: '',
    status: 'completed',
    remarks: ''
  })

  Object.assign(seatForm, {
    seat_id: '',
    room_id: '',
    new_status: 'available',
    user_id: '',
    start_time: '',
    end_time: '',
    reason: ''
  })

  customScript.value = ''
  customScriptName.value = ''
  customParamRows.value = []
  excelRows.value = []
  paramFileList.value = []

  ElMessage.info('已重置')
}

const handleParamExcelChange = async (file: any) => {
  if (!file?.raw) return
  try {
    const formData = new FormData()
    formData.append('file', file.raw)

    const response = await axios.post(`${API_BASE}/parse-params-excel`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    if (response.data.success) {
      const names: string[] = response.data.param_names || []
      const rows: Array<Record<string, any>> = response.data.rows || []
      if (!rows.length) {
        ElMessage.warning('Excel 中没有数据行')
        return
      }

      excelRows.value = rows

      const prevTypes = new Map(
        customParamRows.value.filter(p => p.name.trim()).map(p => [p.name.trim(), p.type])
      )
      const first = rows[0] || {}
      customParamRows.value = names.map(name => ({
        name,
        type: prevTypes.get(name) || inferParamType(first[name]),
        value: first[name] == null ? '' : String(first[name])
      }))

      ElMessage.success(
        `已导入 ${rows.length} 行数据, ${names.length} 个参数, 将批量生成 ${rows.length} 条 SQL`
      )
    } else {
      ElMessage.error(response.data.message || '解析参数 Excel 失败')
    }
  } catch (error: any) {
    ElMessage.error(
      '解析参数 Excel 失败: ' + (error?.response?.data?.detail || error.message || '未知错误')
    )
  }
}

const handleSeatMapFileChange = async (file: any) => {
  try {
    const formData = new FormData()
    formData.append('file', file.raw)

    const response = await axios.post('/api/v1/sql/parse-seatmap', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    if (response.data.success) {
      seatMapData.value = response.data.data
      seatMapColumns.value = response.data.columns
      seatMapSessions.value = response.data.sessions || []

      if (seatMapSessions.value.length > 1) {
        activeSessionId.value = seatMapSessions.value[0]
        ElMessage.success(
          `已加载 ${seatMapData.value.length} 行, 共 ${seatMapSessions.value.length} 个场次, 当前显示 session ${activeSessionId.value}`
        )
      } else {
        activeSessionId.value = seatMapSessions.value[0] ?? null
        ElMessage.success(`已加载 ${seatMapData.value.length} 行座位数据`)
      }

      batches.value.forEach(b => { b.seats = [] })
      modifiedSeats.value.clear()
    }
  } catch (error: any) {
    ElMessage.error('解析座位图失败: ' + (error.message || '未知错误'))
  }
}

const clearSeatMapData = () => {
  seatMapData.value = []
  seatMapColumns.value = []
  seatMapSessions.value = []
  activeSessionId.value = null
  batches.value.forEach(b => { b.seats = [] })
  modifiedSeats.value.clear()
  modifiedSeatsList.value = []
  seatMapFileList.value = []
}

const clearModifiedList = () => {
  modifiedSeatsList.value = []
  modifiedSeats.value.clear()
}

const getStatusTagType = (status: number) => {
  if (status === 0) return 'info'
  if (status === 1) return 'success'
  if (status === 33) return 'warning'
  if (status === 65) return 'danger'
  return 'primary'
}

const getSeatColor = (status: number | null) => {
  if (status === null || status === undefined) return '#CCCCCC'
  const val = Number(status)

  if (val === 0) return '#CCCCCC'
  if (val === 1) return '#90EE90'
  if (val === 33) return '#FFD700'
  if (val === 65) return '#FF6347'
  if (val === 513) return '#FF69B4'
  if (val === 545) return '#FFA500'
  if (val === 577) return '#DC143C'

  return '#ADD8E6'
}

const getSeatClass = (status: number | null) => {
  if (status === null || status === undefined) return ''
  return `status-${Number(status)}`
}

const isSeatModified = (rowId: number, colId: number) => {
  const sid = activeSessionId.value
  return modifiedSeatsList.value.some(seat =>
    (sid == null || seat.sessionId == null || seat.sessionId === sid) &&
    seat.rowId === rowId && seat.colId === colId
  )
}

const seatStatusDescription: Record<number, string> = {
  0: "不可用",
  1: "可用",
  33: "边界",
  65: "已售",
  513: "锁定",
  545: "已预订",
  577: "已使用"
}

const getSeatStatusDesc = (status: number) => {
  return seatStatusDescription[status] || `状态${status}`
}

const getSeatStatusTagType = (status: number) => {
  if (status === 0) return 'info'
  if (status === 1) return 'success'
  if (status === 33) return 'warning'
  if (status === 65) return 'danger'
  return 'primary'
}

const addSeatToList = () => {
  if (!seatForm.session_id) {
    ElMessage.warning('请填写场次ID')
    return
  }

  if (!seatForm.row_id || !seatForm.col_id || seatForm.status_value === null) {
    ElMessage.warning('请填写完整的行号、列号和状态')
    return
  }

  const exists = seatEditList.value.some(
    seat => seat.sessionId === seatForm.session_id && seat.rowId === seatForm.row_id && seat.colId === seatForm.col_id
  )

  if (exists) {
    ElMessage.warning('该座位已添加')
    return
  }

  seatEditList.value.push({
    sessionId: seatForm.session_id,
    rowId: seatForm.row_id,
    colId: seatForm.col_id,
    statusValue: seatForm.status_value
  })

  seatForm.row_id = null
  seatForm.col_id = null
  seatForm.status_value = null

  ElMessage.success('座位已添加')
}

const removeSeatFromList = (index: number) => {
  seatEditList.value.splice(index, 1)
}

const clearSeatEditList = () => {
  seatEditList.value = []
}

const activeBatch = computed<SeatBatch | undefined>(() =>
  batches.value.find(b => b.id === activeBatchId.value) ?? batches.value[0]
)
const totalSelectedCount = computed(() =>
  batches.value.reduce((sum, b) => sum + b.seats.length, 0)
)

const batchSessions = (batch: SeatBatch): number[] => {
  const sids = new Set<number>()
  batch.seats.forEach(s => { if (s.sessionId != null) sids.add(s.sessionId) })
  return [...sids].sort((a, b) => a - b)
}

const selectionStyle = computed(() => {
  const x = Math.min(selectionRect.x1, selectionRect.x2)
  const y = Math.min(selectionRect.y1, selectionRect.y2)
  const w = Math.abs(selectionRect.x2 - selectionRect.x1)
  const h = Math.abs(selectionRect.y2 - selectionRect.y1)
  return {
    left: `${x}px`,
    top: `${y}px`,
    width: `${w}px`,
    height: `${h}px`
  }
})

const addBatch = () => {
  const idx = batches.value.length
  const id = `b${Date.now()}`
  const color = BATCH_PALETTE[idx % BATCH_PALETTE.length]
  batches.value.push({
    id,
    name: `批次${idx + 1}`,
    status: 1,
    statusDesc: statusDescription[1] || '可用',
    color,
    seats: []
  })
  activeBatchId.value = id
}

const removeBatch = (id: string) => {
  if (batches.value.length <= 1) return
  const idx = batches.value.findIndex(b => b.id === id)
  if (idx < 0) return
  batches.value.splice(idx, 1)
  if (activeBatchId.value === id) {
    activeBatchId.value = batches.value[0].id
  }
}

const seatMatchedBySession = (batchSeat: { rowIdx: number; col: string; sessionId?: number }, rowIdx: number, col: string, sessionId?: number) => {
  if (sessionId !== undefined && sessionId !== null &&
      batchSeat.sessionId !== undefined && batchSeat.sessionId !== null) {
    return batchSeat.rowIdx === rowIdx && batchSeat.col === col && batchSeat.sessionId === sessionId
  }
  return batchSeat.rowIdx === rowIdx && batchSeat.col === col
}

const findSeatBatch = (rowIdx: number, col: string, sessionId?: number): SeatBatch | undefined =>
  batches.value.find(b => b.seats.some(s => seatMatchedBySession(s, rowIdx, col, sessionId)))

const addSeatToActiveBatch = (rowIdx: number, col: string) => {
  const sid = activeSessionId.value ?? seatMapData.value[rowIdx]?.Session_lngSessionId
  const existing = findSeatBatch(rowIdx, col, sid)
  const target = activeBatch.value
  if (!target) return
  if (existing && existing.id === target.id) return
  if (existing) {
    existing.seats = existing.seats.filter(s => !seatMatchedBySession(s, rowIdx, col, sid))
  }
  if (!target.seats.some(s => seatMatchedBySession(s, rowIdx, col, sid))) {
    target.seats.push({ rowIdx, col, sessionId: sid })
  }
}

const removeSeatFromBatch = (rowIdx: number, col: string) => {
  const sid = activeSessionId.value ?? seatMapData.value[rowIdx]?.Session_lngSessionId
  const b = findSeatBatch(rowIdx, col, sid)
  if (!b) return
  b.seats = b.seats.filter(s => !seatMatchedBySession(s, rowIdx, col, sid))
}

const toggleSeatInActiveBatch = (rowIdx: number, col: string) => {
  const sid = activeSessionId.value ?? seatMapData.value[rowIdx]?.Session_lngSessionId
  const existing = findSeatBatch(rowIdx, col, sid)
  if (existing && existing.id === activeBatchId.value) {
    removeSeatFromBatch(rowIdx, col)
  } else {
    addSeatToActiveBatch(rowIdx, col)
  }
}

const getSeatBatchClass = (rowIdx: number, col: string) => {
  const b = findSeatBatch(rowIdx, col)
  if (!b) return ''
  return b.id === activeBatchId.value ? 'in-active-batch' : 'in-other-batch'
}

const getSeatCellStyle = (rowIdx: number, col: string, originalStatus: number) => {
  const b = findSeatBatch(rowIdx, col)
  const bg = b ? b.color : getSeatColor(originalStatus)
  const outline = b ? `2px solid ${b.id === activeBatchId.value ? '#222' : b.color}` : 'none'
  return { backgroundColor: bg, boxShadow: outline === 'none' ? 'none' : `inset 0 0 0 ${outline}` }
}

const onBatchStatusChange = (batch: SeatBatch, v: number | string | undefined) => {
  const num = Number(v ?? 0)
  batch.status = num
  batch.statusDesc = statusDescription[num as keyof typeof statusDescription] || `自定义${num}`
}

const statusDescription = {
  0: "不可用",
  1: "可用",
  33: "边界",
  65: "已售",
  513: "锁定",
  545: "已预订",
  577: "已使用"
}

const selectAllSeats = () => {
  const target = activeBatch.value
  if (!target) return
  visibleRows.value.forEach(vr => {
    seatMapColumns.value.forEach(col => {
      if (col.startsWith('SessionRA_intSeatStatus')) {
        addSeatToActiveBatch(vr.rawIdx, col)
      }
    })
  })
  ElMessage.success(`已将当前场次 ${activeSessionId.value ?? '全部'} 的全部座位加入批次"${target.name}"`)
}

const clearSelection = () => {
  batches.value.forEach(b => { b.seats = [] })
}

const applyStatusChange = () => {
  let totalApplied = 0
  let skippedBatches: string[] = []
  batches.value.forEach(batch => {
    if (batch.seats.length === 0) return
    if (batch.status === null || batch.status === undefined || Number.isNaN(batch.status)) {
      skippedBatches.push(batch.name)
      return
    }
    batch.seats.forEach(seat => {
      const sid = seat.sessionId ?? activeSessionId.value ?? seatMapData.value[seat.rowIdx]?.Session_lngSessionId
      const key = `${sid}::${seat.rowIdx}-${seat.col}`
      const oldValue = seatMapData.value[seat.rowIdx][seat.col]
      const newValue = batch.status
      const colIdx = seatMapColumns.value.indexOf(seat.col)
      const colId = colIdx + 1
      const rowId = seatMapData.value[seat.rowIdx].ScreenD_bytGridRowId

      // 本地预览更新
      seatMapData.value[seat.rowIdx][seat.col] = newValue

      modifiedSeats.value.set(`${batch.id}::${key}`, {
        batchId: batch.id,
        rowIdx: seat.rowIdx,
        col: seat.col,
        colId,
        rowId,
        newValue,
        oldValue,
        sessionId: sid
      })

      const existingIdx = modifiedSeatsList.value.findIndex(
        item => item.sessionId === sid && item.rowId === rowId && item.colId === colId
      )

      const desc = statusDescription[newValue as keyof typeof statusDescription] || `状态${newValue}`

      const entry = {
        rowId: rowId as number,
        colId,
        oldValue: oldValue as number,
        newValue,
        statusDesc: desc,
        colName: seat.col,
        batchId: batch.id,
        batchName: batch.name,
        batchColor: batch.color,
        sessionId: sid
      }

      if (existingIdx >= 0) {
        modifiedSeatsList.value[existingIdx] = entry
      } else {
        modifiedSeatsList.value.push(entry)
      }
      totalApplied++
    })
  })

  if (totalApplied > 0) {
    batches.value.forEach(b => { b.seats = [] })
  }

  if (skippedBatches.length > 0 && totalApplied > 0) {
    ElMessage.warning(
      `已更新 ${totalApplied} 个座位;但批次 [${skippedBatches.join(', ')}] 状态值为空已跳过。` +
      `请补填状态值后再次点击"应用修改"`
    )
  } else if (skippedBatches.length > 0 && totalApplied === 0) {
    const skippedBatchesWithSeats = batches.value
      .filter(b => b.seats.length > 0 &&
        (b.status === null || b.status === undefined || Number.isNaN(b.status)))
      .map(b => `${b.name}(${b.seats.length}个)`)
    ElMessage.error(
      `批次 [${skippedBatchesWithSeats.join(', ')}] 状态值为空,无法生成 SQL。` +
      `请先在批次卡片中输入状态值(0-999),然后再次点击"应用修改"`
    )
  } else if (totalApplied > 0) {
    // 汇总:跨 session 时显示多场次
    const sids = [...new Set(modifiedSeatsList.value.map(s => s.sessionId))].filter(Boolean)
    const sessionTip = sids.length > 1 ? `(跨 ${sids.length} 个场次)` : ''
    ElMessage.success(`已更新 ${totalApplied} 个座位状态 ${sessionTip}`)
  } else {
    ElMessage.warning('请先在座位图中框选或单击座位加入批次')
  }
}
</script>

<style scoped>
.sql-generator-view {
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

.main-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 30px;
}

.left-panel,
.right-panel {
  background: white;
  border-radius: 16px;
  padding: 30px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
}

.sql-type-selector h3,
.form-section h3,
.result-section h3 {
  margin: 0 0 20px 0;
  color: #333;
  font-size: 20px;
}

.type-cards {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
}

.type-card {
  padding: 20px;
  border: 2px solid #e0e0e0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  display: flex;
  gap: 15px;
  align-items: center;
}

.type-card:hover {
  border-color: #667eea;
  transform: translateY(-2px);
}

.type-card.active {
  border-color: #667eea;
  background: #f0f0ff;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.type-icon {
  font-size: 36px;
}

.type-info h4 {
  margin: 0 0 5px 0;
  font-size: 16px;
  color: #333;
}

.type-info p {
  margin: 0;
  font-size: 12px;
  color: #666;
}

.form-content {
  margin-top: 20px;
}

.input-mode-switch {
  margin-bottom: 20px;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 8px;
}

.text-format-hint {
  margin-top: 15px;
  padding: 15px;
  background: #f0f9ff;
  border: 1px solid #91d5ff;
  border-radius: 6px;
  font-size: 13px;
  color: #666;
}

.text-format-hint p {
  margin: 0 0 8px 0;
  font-weight: 600;
  color: #333;
}

.text-format-hint ul {
  margin: 0;
  padding-left: 20px;
}

.text-format-hint li {
  margin: 4px 0;
}

.form-group {
  margin-bottom: 20px;
}

.status-hint {
  margin-top: 8px;
  font-size: 12px;
  color: #666;
  background: #f5f7fa;
  padding: 6px 10px;
  border-radius: 4px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  color: #333;
  font-weight: 600;
  font-size: 14px;
}

.label-hint {
  font-weight: 400;
  color: #909399;
  font-size: 12px;
}

.param-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  margin-bottom: 10px;
}

.param-source-hint {
  font-size: 12px;
  color: #67c23a;
}

.param-row {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-bottom: 8px;
}

.param-name {
  flex: 1.2;
}

.param-type {
  width: 120px;
  flex: none;
}

.param-value {
  flex: 1.5;
}

.param-empty {
  padding: 10px;
  text-align: center;
  font-size: 13px;
  color: #909399;
  background: #f5f7fa;
  border-radius: 4px;
}

.param-hints {
  margin-top: 8px;
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  font-size: 12px;
}

.hint-error {
  color: #f56c6c;
}

.hint-warn {
  color: #e6a23c;
}

.upload-tip {
  margin-top: 6px;
  font-size: 12px;
  color: #909399;
}

.script-toolbar {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-bottom: 15px;
}

.script-name-input {
  flex: 1;
  min-width: 0;
}

.save-preview {
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
}

.key-value-inputs,
.condition-row {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-bottom: 10px;
}

.action-section {
  margin-top: 30px;
  display: flex;
  gap: 15px;
}

.result-section {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.result-actions {
  display: flex;
  gap: 10px;
}

.sql-content {
  flex: 1;
  background: #f5f5f5;
  border-radius: 8px;
  padding: 20px;
  overflow: auto;
}

.sql-content pre {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
  font-family: 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.6;
  color: #333;
}

.empty-result {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
  font-size: 16px;
}

.validation-section {
  margin-top: 20px;
}

.validation-section h4 {
  margin: 0 0 10px 0;
  color: #333;
}

@media (max-width: 1024px) {
  .main-content {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .type-cards {
    grid-template-columns: 1fr;
  }

  .form-row {
    grid-template-columns: 1fr;
  }

  .action-section {
    flex-direction: column;
  }
}

.seatmap-container {
  background: white;
  border-radius: 12px;
  padding: 20px;
}

.seatmap-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.seatmap-header h4 {
  margin: 0;
  color: #333;
}

.seatmap-upload {
  margin-bottom: 20px;
}

.seatmap-uploader {
  width: 100%;
}

.seatmap-preview {
  margin-top: 20px;
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  color: #666;
}

.seatmap-table-wrapper {
  position: relative;
  overflow-x: auto;
  max-height: 400px;
  overflow-y: auto;
  border: 1px solid #ddd;
  border-radius: 8px;
  user-select: none;
  cursor: crosshair;
  scrollbar-width: auto;
  scrollbar-color: #7a828e #e5e7eb;
}

.seatmap-table-wrapper::-webkit-scrollbar {
  width: 14px;
  height: 14px;
}

.seatmap-table-wrapper::-webkit-scrollbar-track {
  background: #e5e7eb;
  border-radius: 7px;
}

.seatmap-table-wrapper::-webkit-scrollbar-thumb {
  background: #7a828e;
  border: 2px solid #e5e7eb;
  border-radius: 7px;
}

.seatmap-table-wrapper::-webkit-scrollbar-thumb:hover {
  background: #4b5563;
}

.seatmap-table-wrapper::-webkit-scrollbar-corner {
  background: #e5e7eb;
}

.selection-rect {
  position: absolute;
  background: rgba(255, 105, 180, 0.18);
  border: 1.5px dashed #FF69B4;
  border-radius: 2px;
  pointer-events: none;
  z-index: 10;
  box-sizing: border-box;
}

.seatmap-table {
  border-collapse: collapse;
  table-layout: fixed;
}

.seatmap-table th,
.seatmap-table td {
  border: 1px solid #ddd;
  padding: 4px 3px;
  text-align: center;
  font-size: 11px;
}

.seatmap-table th {
  background: #f5f5f5;
  position: sticky;
  top: 0;
  z-index: 1;
}

.seatmap-table .row-index {
  background: #f5f5f5;
  font-weight: bold;
  position: sticky;
  left: 0;
  z-index: 2;
}

.seat-cell {
  cursor: pointer;
  transition: all 0.2s;
  color: #333;
  font-weight: 500;
}

.seat-cell:hover {
  transform: scale(1.1);
  box-shadow: 0 2px 8px rgba(0,0,0,0.2);
}

.seat-cell.in-active-batch {
  outline: 2px solid #222;
  outline-offset: -2px;
}

.seat-cell.in-other-batch {
  outline: 2px dashed #666;
  outline-offset: -2px;
}

.seat-cell.seat-modified {
  outline: 3px solid #409EFF;
  outline-offset: -1px;
}

.seat-cell.seat-modified::after {
  content: '✓';
  position: absolute;
  top: 0;
  left: 0;
  font-size: 10px;
  color: #409EFF;
}

.seatmap-legend {
  display: flex;
  gap: 20px;
  margin: 15px 0;
  padding: 10px;
  background: #f9f9f9;
  border-radius: 8px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.color-box {
  width: 20px;
  height: 20px;
  border-radius: 4px;
  border: 1px solid #ddd;
}

.seatmap-selection {
  padding: 15px;
  background: #f5f5f5;
  border-radius: 8px;
  margin-top: 15px;
}

.selection-info {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-bottom: 12px;
}

.selection-info .hint {
  color: #909399;
  font-size: 12px;
}

.batch-list {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 12px;
  align-items: stretch;
}

.batch-card {
  position: relative;
  background: white;
  border: 2px solid #ddd;
  border-radius: 8px;
  padding: 8px 12px;
  cursor: pointer;
  min-width: 220px;
  transition: all 0.15s ease;
}

.batch-card.active {
  box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.25);
  background: #fafcff;
}

.batch-card.invalid {
  border-style: dashed;
  border-color: #F56C6C !important;
  background: #fef0f0;
}

.batch-card.invalid::before {
  content: '⚠ 请填写状态值';
  position: absolute;
  top: -10px;
  left: 12px;
  background: #F56C6C;
  color: white;
  font-size: 11px;
  padding: 1px 6px;
  border-radius: 3px;
}

.batch-card:hover {
  transform: translateY(-1px);
}

.batch-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.batch-color-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  flex-shrink: 0;
}

.batch-name-input :deep(.el-input__wrapper) {
  padding: 1px 8px;
  font-size: 13px;
  font-weight: 500;
}

.batch-name-input {
  flex: 1;
}

.batch-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.batch-count {
  font-size: 12px;
  color: #909399;
}

.batch-status {
  display: flex;
  align-items: center;
}

.add-batch-btn {
  align-self: center;
  min-width: 120px;
  height: 60px;
}

.session-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.session-chip {
  cursor: pointer;
  user-select: none;
}

.batch-sessions-hint {
  margin-top: 4px;
  padding: 4px 6px;
  font-size: 12px;
  color: #8a6d3b;
  background: #fdf6ec;
  border-radius: 4px;
  line-height: 1.4;
}

.selection-actions {
  display: flex;
  gap: 10px;
  align-items: center;
  padding-top: 8px;
  border-top: 1px dashed #ddd;
}

.modified-seats-list {
  margin-top: 20px;
  background: white;
  border-radius: 8px;
  padding: 15px;
  border: 1px solid #e4e7ed;
}

.modified-seats-list .list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.modified-seats-list .list-header h5 {
  margin: 0;
  color: #333;
}

.seat-list-wrapper {
  border: 1px solid #ebeef5;
  border-radius: 4px;
}

.seat-edit-form {
  background: white;
  border-radius: 12px;
  padding: 20px;
}

.seat-edit-form .form-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.seat-edit-form .form-header h4 {
  margin: 0;
  color: #333;
}

.seat-edit-row {
  display: flex;
  gap: 15px;
  align-items: flex-end;
  background: #f5f5f5;
  padding: 15px;
  border-radius: 8px;
}

.seat-edit-row .form-group {
  flex: 1;
  margin-bottom: 0;
}

.seat-edit-row .btn-cell {
  flex: 0 0 auto;
}

.seat-edit-list {
  margin-top: 20px;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  overflow: hidden;
}

.seat-edit-list .list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 15px;
  background: #f5f5f5;
  border-bottom: 1px solid #ebeef5;
}

.seat-edit-list .list-header h5 {
  margin: 0;
  color: #333;
}
</style>
