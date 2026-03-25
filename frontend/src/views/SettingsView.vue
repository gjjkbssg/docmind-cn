<template>
  <div style="padding: 24px; max-width: 960px; margin: 0 auto;">
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
      <div>
        <h2 style="margin: 0;">API 设置</h2>
        <p style="margin: 8px 0 0; color: #666;">在前端配置 DeepSeek API，无需手动修改 .env。</p>
      </div>
      <el-button @click="$router.push('/documents')">返回</el-button>
    </div>

    <el-card>
      <div style="display: flex; gap: 12px; align-items: center; margin-bottom: 16px; flex-wrap: wrap;">
        <el-tag :type="hasConfiguredKey ? 'success' : 'warning'">
          {{ hasConfiguredKey ? '已配置 API Key' : '未配置 API Key' }}
        </el-tag>
        <span v-if="hasConfiguredKey" style="color: #666; font-size: 14px;">当前 Key：{{ maskedKey }}</span>
        <el-tag :type="hasConfiguredEmbeddingKey ? 'success' : 'info'">
          {{ hasConfiguredEmbeddingKey ? '已配置 Embedding Key' : '未配置 Embedding Key（回退本地）' }}
        </el-tag>
        <span v-if="hasConfiguredEmbeddingKey" style="color: #666; font-size: 14px;">Embedding Key：{{ maskedEmbeddingKey }}</span>
      </div>

      <el-form label-position="top">
        <el-form-item label="DeepSeek API Key">
          <el-input
            v-model="deepseekApiKeyInput"
            type="password"
            show-password
            placeholder="留空则保留当前已保存的 Key"
          />
        </el-form-item>
        <el-form-item label="Base URL">
          <el-input v-model="form.deepseek_base_url" placeholder="https://api.deepseek.com" />
        </el-form-item>
        <el-form-item label="模型名称">
          <el-input v-model="form.model_name" placeholder="deepseek-chat" />
        </el-form-item>
        <el-divider />
        <el-form-item label="Embedding API Key">
          <el-input
            v-model="embeddingApiKeyInput"
            type="password"
            show-password
            placeholder="留空则保留当前已保存的 Embedding Key"
          />
        </el-form-item>
        <el-form-item label="Embedding Base URL">
          <el-input v-model="form.embedding_base_url" placeholder="https://open.bigmodel.cn/api/paas/v4/embeddings" />
        </el-form-item>
        <el-form-item label="Embedding 模型">
          <el-input v-model="form.embedding_model" placeholder="embedding-3" />
        </el-form-item>
        <el-form-item label="Embedding 维度">
          <el-input-number v-model="form.embedding_dimensions" :min="256" :max="2048" :step="256" />
        </el-form-item>
        <el-button type="primary" :loading="saving" @click="submit">保存设置</el-button>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { getSettings, saveSettings } from '../api/settings'

const saving = ref(false)
const savedKey = ref('')
const savedEmbeddingKey = ref('')
const deepseekApiKeyInput = ref('')
const embeddingApiKeyInput = ref('')
const form = reactive({
  deepseek_base_url: 'https://api.deepseek.com',
  model_name: 'deepseek-chat',
  embedding_base_url: 'https://open.bigmodel.cn/api/paas/v4/embeddings',
  embedding_model: 'embedding-3',
  embedding_dimensions: 1024,
})

const hasConfiguredKey = computed(() => Boolean(savedKey.value))
const hasConfiguredEmbeddingKey = computed(() => Boolean(savedEmbeddingKey.value))
const maskedKey = computed(() => {
  if (!savedKey.value) return ''
  if (savedKey.value.length <= 8) return '已保存'
  return `${savedKey.value.slice(0, 6)}******${savedKey.value.slice(-4)}`
})

const maskedEmbeddingKey = computed(() => {
  if (!savedEmbeddingKey.value) return ''
  if (savedEmbeddingKey.value.length <= 8) return '已保存'
  return `${savedEmbeddingKey.value.slice(0, 6)}******${savedEmbeddingKey.value.slice(-4)}`
})

const load = async () => {
  const response = await getSettings()
  savedKey.value = response.data.deepseek_api_key || ''
  savedEmbeddingKey.value = response.data.embedding_api_key || ''
  deepseekApiKeyInput.value = ''
  embeddingApiKeyInput.value = ''
  form.deepseek_base_url = response.data.deepseek_base_url
  form.model_name = response.data.model_name
  form.embedding_base_url = response.data.embedding_base_url
  form.embedding_model = response.data.embedding_model
  form.embedding_dimensions = response.data.embedding_dimensions
}

const submit = async () => {
  saving.value = true
  try {
    const payload = {
      deepseek_api_key: deepseekApiKeyInput.value,
      deepseek_base_url: form.deepseek_base_url,
      model_name: form.model_name,
      embedding_api_key: embeddingApiKeyInput.value,
      embedding_base_url: form.embedding_base_url,
      embedding_model: form.embedding_model,
      embedding_dimensions: form.embedding_dimensions,
    }
    const response = await saveSettings(payload)
    savedKey.value = response.data.deepseek_api_key || ''
    savedEmbeddingKey.value = response.data.embedding_api_key || ''
    deepseekApiKeyInput.value = ''
    embeddingApiKeyInput.value = ''
    ElMessage.success('保存成功')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>
