<template>
  <div style="padding: 24px; max-width: 1080px; margin: 0 auto;">
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
      <div>
        <h2 style="margin: 0;">知识库问答</h2>
        <p style="margin: 8px 0 0; color: #666;">基于上传文档进行问答，并展示引用来源。</p>
      </div>
      <el-button @click="$router.push('/documents')">返回文档管理</el-button>
    </div>

    <el-card style="margin-bottom: 16px;">
      <el-form label-position="top">
        <el-form-item label="选择文档">
          <el-select v-model="selectedDocumentIds" multiple placeholder="请选择至少一个文档" style="width: 100%;">
            <el-option
              v-for="item in readyDocuments"
              :key="item.document_id"
              :label="item.name"
              :value="item.document_id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="输入问题">
          <el-input v-model="question" type="textarea" :rows="4" placeholder="请输入你想问的问题" />
        </el-form-item>
        <el-button type="primary" :loading="asking" @click="submitQuestion">开始提问</el-button>
      </el-form>
    </el-card>

    <el-card v-if="answer">
      <template #header>回答</template>
      <div style="white-space: pre-wrap; line-height: 1.8;">{{ answer }}</div>
      <el-divider />
      <div>
        <h4>引用来源</h4>
        <el-empty v-if="sources.length === 0" description="暂无引用来源" />
        <div v-for="source in sources" :key="source.chunk_id" style="margin-bottom: 12px;">
          <el-card shadow="never">
            <div style="font-weight: 600; margin-bottom: 8px;">
              {{ source.document_name }}
              <span v-if="source.page">- 第 {{ source.page }} 页</span>
            </div>
            <div style="color: #666; white-space: pre-wrap;">{{ source.chunk_text }}</div>
            <div style="margin-top: 8px; color: #999;">相关度：{{ source.score }}</div>
          </el-card>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { listDocuments } from '../api/documents'
import { askQuestion } from '../api/qa'

const documents = ref<any[]>([])
const selectedDocumentIds = ref<string[]>([])
const question = ref('')
const asking = ref(false)
const answer = ref('')
const sources = ref<any[]>([])

const readyDocuments = computed(() => documents.value.filter((item) => item.status === 'indexed'))

const fetchDocuments = async () => {
  const response = await listDocuments()
  documents.value = response.data.items
}

const submitQuestion = async () => {
  if (!question.value.trim()) {
    ElMessage.warning('请输入问题')
    return
  }
  if (selectedDocumentIds.value.length === 0) {
    ElMessage.warning('请先选择文档')
    return
  }
  asking.value = true
  try {
    const response = await askQuestion({
      question: question.value,
      document_ids: selectedDocumentIds.value,
      top_k: 4,
    })
    answer.value = response.data.answer
    sources.value = response.data.sources
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '提问失败')
  } finally {
    asking.value = false
  }
}

onMounted(fetchDocuments)
</script>
