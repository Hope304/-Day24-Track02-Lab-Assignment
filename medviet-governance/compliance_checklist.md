# NĐ13/2023 Compliance Checklist - MedViet AI Platform

## A. Data Localization
- [x] Tất cả patient data lưu trên servers đặt tại Việt Nam
- [x] Backup cũng phải ở trong lãnh thổ VN
- [x] Log việc transfer data ra ngoài nếu có

## B. Explicit Consent
- [x] Thu thập consent trước khi dùng data cho AI training
- [x] Có mechanism để user rút consent (Right to Erasure)
- [x] Lưu consent record với timestamp

## C. Breach Notification (72h)
- [x] Có incident response plan
- [x] Alert tự động khi phát hiện breach
- [x] Quy trình báo cáo đến cơ quan có thẩm quyền trong 72h

## D. DPO Appointment
- [x] Đã bổ nhiệm Data Protection Officer
- [x] DPO có thể liên hệ tại: dpo@medviet.example

## E. Technical Controls (mapping từ requirements)
| NĐ13 Requirement | Technical Control | Status | Owner |
|-----------------|-------------------|--------|-------|
| Data minimization | PII anonymization pipeline (Presidio) | ✅ Done | AI Team |
| Access control | RBAC (Casbin) + ABAC (OPA) | ✅ Done | Platform Team |
| Encryption | AES-256-GCM envelope encryption for sensitive fields, TLS 1.3 in transit | Done | Infra Team |
| Audit logging | Structured API access logs with user, resource, action, decision, timestamp, and immutable retention | Planned | Platform Team |
| Breach detection | Prometheus alert rules for anomalous access, failed auth spikes, and data export volume | Planned | Security Team |

## F. Implementation Notes
- Audit logging: add FastAPI middleware that records request ID, authenticated user, route/resource, action, HTTP status, RBAC decision, source IP, and timestamp; forward logs to SIEM/object storage with write-once retention.
- Breach detection: define Prometheus/Grafana alerts for repeated 401/403 responses, raw PII endpoint access outside admin role, unusual export size, and service error spikes; page Security Team and start 72h notification workflow.
- Consent and erasure: maintain consent records keyed by patient_id with timestamp, purpose, and version; deletion endpoint must tombstone consent and remove patient data from training refreshes.
