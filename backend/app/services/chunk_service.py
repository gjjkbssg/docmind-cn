class ChunkService:
    @staticmethod
    def chunk(parsed_items: list[dict], chunk_size: int = 500, overlap: int = 100) -> list[dict]:
        chunks: list[dict] = []
        for item in parsed_items:
            text = ' '.join(item['text'].split())
            start = 0
            chunk_index = 0
            while start < len(text):
                end = min(len(text), start + chunk_size)
                chunk_text = text[start:end].strip()
                if chunk_text:
                    chunks.append(
                        {
                            'chunk_index': chunk_index,
                            'text': chunk_text,
                            'page_no': item.get('page_no'),
                            'start_offset': start,
                            'end_offset': end,
                        }
                    )
                    chunk_index += 1
                if end >= len(text):
                    break
                start = max(end - overlap, 0)
        return chunks
