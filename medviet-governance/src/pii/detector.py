# src/pii/detector.py
import re
from dataclasses import dataclass

from presidio_analyzer import AnalyzerEngine


@dataclass
class SimpleRecognizerResult:
    entity_type: str
    start: int
    end: int
    score: float


class SimpleVietnameseAnalyzer:
    patterns = {
        "VN_CCCD": (re.compile(r"(?<!\d)\d{12}(?!\d)"), 0.9),
        "VN_PHONE": (re.compile(r"(?<!\d)0[35789]\d{8}(?!\d)"), 0.85),
        "EMAIL_ADDRESS": (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), 0.9),
        "PERSON": (re.compile(r"(?i)(?:bệnh nhân|bac si|bác sĩ|ho ten|họ tên)\s*:?\s*([A-ZÀ-Ỹ][\wÀ-ỹ]+(?:\s+[A-ZÀ-Ỹ][\wÀ-ỹ]+){1,4})"), 0.8),
    }

    def analyze(self, text: str, language: str = "vi", entities: list | None = None, **kwargs) -> list:
        requested = entities or list(self.patterns)
        results = []
        for entity in requested:
            if entity not in self.patterns:
                continue
            pattern, score = self.patterns[entity]
            for match in pattern.finditer(str(text)):
                start, end = match.span(1) if entity == "PERSON" and match.lastindex else match.span()
                results.append(SimpleRecognizerResult(entity, start, end, score))
        return results

def build_vietnamese_analyzer() -> AnalyzerEngine:
    """
    TODO: Xây dựng AnalyzerEngine với các recognizer tùy chỉnh cho VN.
    """
    return SimpleVietnameseAnalyzer()


def detect_pii(text: str, analyzer: AnalyzerEngine) -> list:
    """
    TODO: Detect PII trong text tiếng Việt.
    Trả về list các RecognizerResult.
    Entities cần detect: PERSON, EMAIL_ADDRESS, VN_CCCD, VN_PHONE
    """
    results = analyzer.analyze(
        text=str(text),
        language="vi",
        entities=["PERSON", "EMAIL_ADDRESS", "VN_CCCD", "VN_PHONE"]
    )
    return results
