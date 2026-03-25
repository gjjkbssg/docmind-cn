import math
from collections import Counter

import httpx


class EmbeddingService:
    dimensions = 64
    batch_size = 64

    @classmethod
    def get_runtime_config(cls, config: dict) -> dict:
        api_key = config.get('embedding_api_key', '')
        if not api_key:
            return {'mode': 'local'}
        return {
            'mode': 'remote',
            'api_key': api_key,
            'base_url': config.get('embedding_base_url', 'https://open.bigmodel.cn/api/paas/v4/embeddings'),
            'model': config.get('embedding_model', 'embedding-3'),
            'dimensions': int(config.get('embedding_dimensions', 1024)),
        }

    @classmethod
    def extract_batch_embeddings(cls, payload: dict) -> list[list[float]]:
        data = sorted(payload.get('data', []), key=lambda item: item.get('index', 0))
        return [item['embedding'] for item in data]

    @classmethod
    def embed_text(cls, text: str, runtime_config: dict | None = None) -> list[float]:
        return cls.embed_texts([text], runtime_config)[0]

    @classmethod
    def embed_texts(cls, texts: list[str], runtime_config: dict | None = None) -> list[list[float]]:
        if runtime_config and runtime_config.get('mode') == 'remote':
            return cls.embed_texts_remote(texts, runtime_config)
        return [cls.embed_text_local(text) for text in texts]

    @classmethod
    def embed_text_local(cls, text: str) -> list[float]:
        sanitized = ''.join(char for char in text.lower() if not char.isspace())
        grams = [sanitized[index:index + 2] for index in range(max(len(sanitized) - 1, 1))]
        if not grams:
            grams = [sanitized or text]
        counter = Counter(grams)
        vector = [0.0] * cls.dimensions
        for gram, count in counter.items():
            bucket = hash(gram) % cls.dimensions
            vector[bucket] += float(count)
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]

    @classmethod
    def embed_texts_remote(cls, texts: list[str], runtime_config: dict) -> list[list[float]]:
        vectors: list[list[float]] = []
        for offset in range(0, len(texts), cls.batch_size):
            batch = texts[offset: offset + cls.batch_size]
            response = httpx.post(
                runtime_config['base_url'],
                headers={
                    'Authorization': f"Bearer {runtime_config['api_key']}",
                    'Content-Type': 'application/json',
                },
                json={
                    'model': runtime_config['model'],
                    'input': batch,
                    'dimensions': runtime_config['dimensions'],
                },
                timeout=60,
            )
            response.raise_for_status()
            vectors.extend(cls.extract_batch_embeddings(response.json()))
        return vectors
