<template>
  <div style="padding: 24px; max-width: 1080px; margin: 0 auto;">
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
      <div>
        <h2 style="margin: 0;">docmind-cn</h2>
        <p style="margin: 8px 0 0; color: #666;">中文本地知识库问答系统，支持 DeepSeek 与文档引用追踪。</p>
      </div>
      <div style="display: flex; gap: 8px;">
        <el-button @click="$router.push('/settings')">API 设置</el-button>
        <el-button type="primary" @click="$router.push('/ask')">前往问答</el-button>
      </div>
    </div>

    <el-card>
      <div style="display: flex; gap: 12px; align-items: center; margin-bottom: 16px;">
        <input type="file" accept=".pdf,.txt,.md" @change="onFileChange" />
        <el-button type="primary" :loading="uploading" @click="submitUpload">上传文档</el-button>
      </div>

      <el-table :data="documents" v-loading="loading" style="width: 100%;">
        <el-table-column prop="name" label="文档名称" />
        <el-table-column prop="file_type" label="类型" width="100" />
        <el-table-column prop="status" label="状态" width="140">
          <template #default="scope">
            <el-tag :type="statusTagType(scope.row.status)">{{ scope.row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="进度" min-width="260">
          <template #default="scope">
            <div v-if="scope.row.status === 'processing' || scope.row.status === 'failed'">
              <div style="display: flex; justify-content: space-between; font-size: 12px; color: #666; margin-bottom: 4px;">
                <span>{{ stepLabel(scope.row.current_step) }}</span>
                <span>{{ scope.row.progress || 0 }}%</span>
              </div>
              <el-progress :percentage="scope.row.progress || 0" :status="scope.row.status === 'failed' ? 'exception' : undefined" />
              <div v-if="scope.row.error_message" style="color: #d03050; font-size: 12px; margin-top: 4px;">{{ scope.row.error_message }}</div>
            </div>
            <span v-else>{{ scope.row.status === 'indexed' ? '完成' : '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="chunk_count" label="分块数" width="100" />
        <el-table-column label="操作" width="180">
          <template #default="scope">
            <el-button type="primary" link @click="handleReindex(scope.row.document_id)">重建索引</el-button>
            <el-button type="danger" link @click="removeDocument(scope.row.document_id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { deleteDocument, listDocuments, reindexDocument, uploadDocument } from '../api/documents'

const loading = ref(false)
const uploading = ref(false)
const documents = ref<any[]>([])
const selectedFile = ref<File | null>(null)
let pollTimer: number | undefined

const statusTagType = (status: string) => {
  if (status === 'indexed') return 'success'
  if (status === 'failed') return 'danger'
  if (status === 'processing') return 'warning'
  return 'info'
}

const stepLabel = (step?: string) => {
  const mapping: Record<string, string> = {
    uploading: '准备上传',
    parsing: '解析文档中',
    chunking: '切分文本中',
    embedding: '生成向量中',
    done: '处理完成',
    failed: '处理失败',
  }
  return mapping[step || ''] || '处理中'
}

const fetchDocuments = async () => {
  loading.value = true
  try {
    const response = await listDocuments()
    documents.value = response.data.items
  } finally {
    loading.value = false
  }
}

const startPolling = () => {
  stopPolling()
  pollTimer = window.setInterval(async () => {
    await fetchDocuments()
    const hasProcessing = documents.value.some((item) => item.status === 'processing')
    if (!hasProcessing) {
      stopPolling()
    }
  }, 1500)
}

const stopPolling = () => {
  if (pollTimer) {
    window.clearInterval(pollTimer)
    pollTimer = undefined
  }
}

const onFileChange = (event: Event) => {
  const target = event.target as HTMLInputElement
  selectedFile.value = target.files?.[0] || null
}

const submitUpload = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择文件')
    return
  }
  uploading.value = true
  try {
    await uploadDocument(selectedFile.value)
    ElMessage.success('上传成功，开始后台处理')
    selectedFile.value = null
    const fileInput = document.querySelector('input[type="file"]') as HTMLInputElement | null
    if (fileInput) fileInput.value = ''
    await fetchDocuments()
    startPolling()
  } catch (error) {
    ElMessage.error('上传失败')
  } finally {
    uploading.value = false
  }
}

const handleReindex = async (documentId: string) => {
  try {
    await reindexDocument(documentId)
    ElMessage.success('已开始重建索引')
    await fetchDocuments()
    startPolling()
  } catch (error) {
    ElMessage.error('重建索引失败')
  }
}

const removeDocument = async (documentId: string) => {
  try {
    await deleteDocument(documentId)
    ElMessage.success('删除成功')
    await fetchDocuments()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

onMounted(async () => {
  await fetchDocuments()
  if (documents.value.some((item) => item.status === 'processing')) {
    startPolling()
  }
})

onUnmounted(() => {
  stopPolling()
})
</script>
