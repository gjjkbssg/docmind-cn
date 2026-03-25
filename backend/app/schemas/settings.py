from pydantic import BaseModel


class SettingsPayload(BaseModel):
    deepseek_api_key: str
    deepseek_base_url: str
    model_name: str
    embedding_api_key: str = ''
    embedding_base_url: str = 'https://open.bigmodel.cn/api/paas/v4/embeddings'
    embedding_model: str = 'embedding-3'
    embedding_dimensions: int = 1024
