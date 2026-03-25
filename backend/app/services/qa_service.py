import httpx

from app.core.config import settings
from app.services.retrieval_service import RetrievalService
from app.services.settings_service import SettingsService


class QAService:
    def __init__(self) -> None:
        self.retrieval_service = RetrievalService()

    async def ask(self, question: str, document_ids: list[str], top_k: int) -> dict:
        results = self.retrieval_service.search(question, top_k=top_k, document_ids=document_ids)
        if not results:
            return {'answer': '未找到可用依据，请尝试换个问题。', 'sources': []}

        context = []
        for index, item in enumerate(results, start=1):
            page = item['metadata'].get('page_no')
            page_text = f"页码：{page}" if page and page != -1 else '页码：未知'
            context.append(f"[{index}] 文档：{item['metadata']['document_name']}，{page_text}\n{item['chunk_text']}")

        prompt = (
            '你是一个中文知识库问答助手。只能根据提供的文档片段回答。'
            '如果依据不足，请明确说未找到依据。回答后不要编造。\n\n'
            f"问题：{question}\n\n参考资料：\n" + '\n\n'.join(context)
        )

        runtime_settings = SettingsService().get_settings()
        api_key = runtime_settings.get('deepseek_api_key') or settings.deepseek_api_key
        base_url = runtime_settings.get('deepseek_base_url') or settings.deepseek_base_url
        model_name = runtime_settings.get('model_name') or settings.model_name

        if not api_key:
            answer = 'DeepSeek API Key 未配置，当前仅返回检索结果。'
        else:
            async with httpx.AsyncClient(timeout=60) as client:
                response = await client.post(
                    f"{base_url}/chat/completions",
                    headers={
                        'Authorization': f'Bearer {api_key}',
                        'Content-Type': 'application/json',
                    },
                    json={
                        'model': model_name,
                        'messages': [
                            {'role': 'system', 'content': '你是一个严谨的中文知识库问答助手。'},
                            {'role': 'user', 'content': prompt},
                        ],
                        'temperature': 0.2,
                    },
                )
                response.raise_for_status()
                answer = response.json()['choices'][0]['message']['content']

        sources = [
            {
                'document_id': item['metadata']['document_id'],
                'document_name': item['metadata']['document_name'],
                'chunk_id': item['metadata']['chunk_id'],
                'chunk_text': item['chunk_text'],
                'page': None if item['metadata'].get('page_no') == -1 else item['metadata'].get('page_no'),
                'score': round(float(item['score']), 4),
            }
            for item in results
        ]
        return {'answer': answer, 'sources': sources}
