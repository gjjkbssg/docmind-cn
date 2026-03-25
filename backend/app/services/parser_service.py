from pathlib import Path

import fitz


class ParserService:
    @staticmethod
    def parse(file_path: str, file_type: str) -> list[dict]:
        if file_type == 'pdf':
            return ParserService._parse_pdf(file_path)
        text = Path(file_path).read_text(encoding='utf-8', errors='ignore')
        return [{"text": text, "page_no": None}]

    @staticmethod
    def _parse_pdf(file_path: str) -> list[dict]:
        result: list[dict] = []
        with fitz.open(file_path) as doc:
            for index, page in enumerate(doc, start=1):
                text = page.get_text("text").strip()
                if text:
                    result.append({"text": text, "page_no": index})
        return result
