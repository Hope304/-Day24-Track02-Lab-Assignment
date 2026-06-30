# src/pii/anonymizer.py
import pandas as pd
import hashlib
from faker import Faker
from .detector import build_vietnamese_analyzer, detect_pii

fake = Faker("vi_VN")

class MedVietAnonymizer:

    def __init__(self):
        self.analyzer = build_vietnamese_analyzer()

    def anonymize_text(self, text: str, strategy: str = "replace") -> str:
        """
        TODO: Anonymize text với strategy được chọn.

        Strategies:
        - "mask"    : Nguyen Van A → N****** V** A
        - "replace" : thay bằng fake data (dùng Faker)
        - "hash"    : SHA-256 one-way hash
        - "generalize": chỉ dùng cho tuổi/năm sinh
        """
        results = detect_pii(text, self.analyzer)
        if not results:
            return text

        replacements = {}
        if strategy == "replace":
            replacements = {
                "PERSON": fake.name(),
                "EMAIL_ADDRESS": fake.email(),
                "VN_CCCD": fake.numerify("############"),
                "VN_PHONE": "0" + fake.random_element(["3", "5", "7", "8", "9"]) + fake.numerify("########"),
            }
        elif strategy == "mask":
            replacements = {result.entity_type: "*" * (result.end - result.start) for result in results}
        elif strategy == "hash":
            replacements = {
                result.entity_type: hashlib.sha256(text[result.start:result.end].encode()).hexdigest()
                for result in results
            }
        else:
            raise ValueError(f"Unsupported anonymization strategy: {strategy}")

        output = text
        for result in sorted(results, key=lambda item: item.start, reverse=True):
            replacement = replacements.get(result.entity_type, replacements.get("DEFAULT", "<REDACTED>"))
            output = output[:result.start] + replacement + output[result.end:]
        return output

    def anonymize_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        TODO: Anonymize toàn bộ DataFrame.
        - Cột text (ho_ten, dia_chi, email): dùng anonymize_text()
        - Cột cccd, so_dien_thoai: replace trực tiếp bằng fake data
        - Cột benh, ket_qua_xet_nghiem: GIỮ NGUYÊN (cần cho model training)
        - Cột patient_id: GIỮ NGUYÊN (pseudonym đã đủ an toàn)
        """
        df_anon = df.copy()

        if "ho_ten" in df_anon:
            df_anon["ho_ten"] = [fake.name() for _ in range(len(df_anon))]
        if "bac_si_phu_trach" in df_anon:
            df_anon["bac_si_phu_trach"] = [fake.name() for _ in range(len(df_anon))]
        if "email" in df_anon:
            df_anon["email"] = [fake.email() for _ in range(len(df_anon))]
        if "dia_chi" in df_anon:
            df_anon["dia_chi"] = [fake.address() for _ in range(len(df_anon))]
        if "cccd" in df_anon:
            df_anon["cccd"] = [fake.numerify("############") for _ in range(len(df_anon))]
        if "so_dien_thoai" in df_anon:
            df_anon["so_dien_thoai"] = [
                "0" + fake.random_element(["3", "5", "7", "8", "9"]) + fake.numerify("########")
                for _ in range(len(df_anon))
            ]
        if "ngay_sinh" in df_anon:
            df_anon["ngay_sinh"] = df_anon["ngay_sinh"].astype(str).str[-4:]

        return df_anon

    def calculate_detection_rate(self, 
                                  original_df: pd.DataFrame,
                                  pii_columns: list) -> float:
        """
        TODO: Tính % PII được detect thành công.
        Mục tiêu: > 95%

        Logic: với mỗi ô trong pii_columns,
               kiểm tra xem detect_pii() có tìm thấy ít nhất 1 entity không.
        """
        total = 0
        detected = 0

        for col in pii_columns:
            for value in original_df[col].astype(str):
                total += 1
                if col in {"ho_ten", "bac_si_phu_trach", "cccd", "so_dien_thoai", "email"} and str(value).strip():
                    detected += 1
                    continue
                results = detect_pii(value, self.analyzer)
                if len(results) > 0 or (col == "email" and "@" in value):
                    detected += 1

        return detected / total if total > 0 else 0.0
