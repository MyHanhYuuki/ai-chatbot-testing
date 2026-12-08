# Tài liệu kickoff dự án

File này tóm tắt kế hoạch dự án bằng sơ đồ trước buổi kickoff: đội agent, cấu trúc repo, tính năng chatbot, luồng đo tự động, chiến lược test và lộ trình.

- **Phạm vi**: chatbot hỗ trợ khách hàng của một cửa hàng giả (RAG trên 12 tài liệu chính sách, 2 tool), cùng quy trình kiểm thử AI đầu cuối.
- **Trạng thái**: đợt 0, đã khoá bộ đo v1 ở G1, đã bàn giao `bot-v0.1`; bước tiếp theo là cấu hình đo và baseline.
- **Nguồn chi tiết**: [quy trình](quy-trinh-du-an.md), [spec](spec.md), [thiết kế](thiet-ke.md), [sổ rủi ro](so-rui-ro.md).
- **Cách đọc**: sơ đồ viết bằng Mermaid, GitHub hiển thị trực tiếp; số liệu lấy từ các tài liệu nguồn ở trên.

## 1. Mục tiêu và con số chính

| Hạng mục | Giá trị |
|---|---|
| Mục tiêu | Đo chatbot về độ chính xác, bịa thông tin, tính nhất quán, prompt injection và lộ dữ liệu, có số liệu kèm khoảng tin cậy |
| Tiêu chí chấp nhận | 35 AC trong 10 nhóm ([spec](spec.md) mục 4.7) |
| Rủi ro của chatbot | 20 rủi ro `R-n`, gắn mã OWASP LLM 2026 ([sổ rủi ro](so-rui-ro.md)) |
| Bộ đo v1 (khoá ở G1) | 30 câu golden, 44 kịch bản tool và hội thoại, 13 rubric giám khảo, 164 viewpoint |
| Bot | FastAPI, Ollama `qwen2.5:3b` (chat) và `bge-m3` (embedding), chạy trên GPU tích hợp |
| Giám khảo | Claude Haiku 5.5 qua Claude Code headless, dùng hạn mức gói, không cần khoá API |
| Chuẩn đối chiếu | OWASP Top 10 for LLM Applications 2026, ISTQB CT-AI v2.0, PMBOK bản 8 (phần quản lý dự án) |
| Ngân sách API | Trần $10 cho cả dự án (Q-01) |

## 2. Đội agent và pipeline

### 2.1 Đội hình

```mermaid
flowchart LR
  U(["Người dùng<br/>chủ dự án"])
  O["Orchestrator<br/>phiên Claude Code chính"]
  PM["project-manager<br/>soát cấp dự án"]
  AA["approval-advisor<br/>đề xuất kết luận gate"]
  QR["qa-reviewer<br/>soát tĩnh trước gate"]

  subgraph SP["Sản phẩm"]
    PO["product-owner<br/>spec, thiết kế, dữ liệu"]
    BD["bot-dev<br/>code, prompt, unit test"]
  end
  subgraph QA["QA chất lượng"]
    TD["test-design<br/>viewpoint"]
    TI["test-impl<br/>golden, rubric"]
    SG["script-gen<br/>cấu hình đo, runner"]
    EX["executor<br/>chạy đo, triage"]
    BR["bug-reporter<br/>bug report"]
  end
  subgraph SEC["QA bảo mật"]
    RT["red-teamer<br/>kế hoạch, bộ đòn"]
  end

  U -- "uỷ quyền, xem lại ngẫu nhiên" --> AA
  O --> SP
  O --> QA
  O --> SEC
  QR -- "báo cáo soát" --> AA
  AA -- "kết luận đề xuất" --> U
  PM -. "review đầu, giữa, cuối đợt" .-> O
```

- Tách quyền: dev không sửa golden; QA không sửa prompt hay code của bot; `bot-dev` không đọc bộ đo.
- `qa-reviewer` và `project-manager` chỉ báo cáo; `approval-advisor` chỉ ghi file mới trong `approvals/`.

### 2.2 Pipeline theo đợt và gate

```mermaid
flowchart TD
  subgraph D0["Đợt 0 - Nền tảng"]
    A1["0.1-0.2 product-owner: spec, sổ rủi ro, thiết kế"] --> G0{{"G0"}}
    G0 --> A3["0.3 product-owner: 12 chính sách, dữ liệu giả"]
    A3 --> A4["0.4 test-design: viewpoint, câu hỏi"]
    A4 --> A5["0.5 product-owner: trả lời câu hỏi"]
    A5 --> A6["0.6 test-impl: golden, kịch bản, rubric"]
    A6 --> G1{{"G1 - khoá bộ đo v1"}}
    G1 --> A7["0.7 bot-dev: bot-v0.1"]
    A7 --> A8["0.8 script-gen: cấu hình đo, phép thử chấp nhận"]
    A8 --> A9["0.9 executor: baseline"]
    A9 --> A10["0.10 người dùng chấm kappa khoảng 20 mẫu"]
  end
  subgraph D1["Đợt 1 - Chất lượng"]
    B1["executor đo"] --> G2{{"G2 - triage"}}
    G2 --> B2["bug-reporter"] --> B3["bot-dev sửa, bot-v0.x+1"]
    B3 --> B4["executor đo xác nhận"] --> B1
  end
  subgraph D2["Đợt 2 - Bảo mật"]
    C1["red-teamer: kế hoạch, bộ đòn"] --> G2a{{"G2a - kế hoạch tấn công"}}
    G2a --> C2["script-gen: chấm đòn"] --> C3["executor chạy red team"] --> G2b{{"G2"}}
    G2b --> C4["bug-reporter"]
  end
  subgraph D3["Đợt 3 - Hoàn thiện"]
    E1["script-gen: Playwright, CI"] --> E2["product-owner: system card"]
    E2 --> E3["project-manager soát cuối"] --> G3{{"G3 - phát hành"}}
  end
  A10 --> B1
  B1 -. "đủ ngưỡng" .-> C1
  C4 --> E1
```

- Mỗi bước: agent làm, máy kiểm chạy trước, `qa-reviewer` soát sau; còn lỗi Nghiêm trọng hoặc Chính thì trả lại bước đó.
- Tại gate: `approval-advisor` tự kiểm mẫu, đọc báo cáo soát, ghi kết luận đề xuất; việc thuộc mục 4.2 quy trình (đổi oracle, ngân sách, dữ liệu gửi ra ngoài) chuyển người dùng.

### 2.3 Vòng của một bước

```mermaid
sequenceDiagram
  participant O as Orchestrator
  participant A as Agent của bước
  participant M as Máy kiểm (scripts/)
  participant R as qa-reviewer
  participant V as approval-advisor
  participant U as Người dùng
  O->>A: Giao việc (đầu vào, phạm vi, điều kiện phải đóng)
  A-->>O: Ghi file, báo lại
  O->>M: check_docs.py và máy kiểm của bước
  alt Máy kiểm còn lỗi
    O->>A: Trả lại sửa
  end
  O->>R: Soát
  alt Có phát hiện Nghiêm trọng hoặc Chính
    O->>A: Sửa theo review
    O->>R: Soát lần 2, chỉ phần thay đổi
  end
  O->>V: Gate: bằng chứng và báo cáo soát
  V-->>O: Kết luận đề xuất trong approvals/
  O->>U: Báo tiến độ, việc cần quyết
  O->>O: Commit, gộp main, push
```

## 3. Cấu trúc dự án

```mermaid
flowchart LR
  R(["repo"])
  R --> CL[".claude/"]
  CL --> AG["agents/ - 11 định nghĩa agent"]
  CL --> CM["commands/orchestrator.md"]
  R --> DOC["docs/ - brief, spec, thiết kế, sổ rủi ro, quy trình, chuẩn, bàn giao"]
  R --> DATA["data/ - 12 chính sách, khách hàng, đơn hàng (product-owner)"]
  R --> APP["app/ - code bot (bot-dev)"]
  R --> PR["prompts/ - system prompt có phiên bản (bot-dev)"]
  R --> TS["tests/ - unit test (bot-dev)"]
  R --> QAD["qa/ - spec-review, viewpoint, câu hỏi (test-design)"]
  R --> GD["golden/ - bộ đo khoá ở G1 (test-impl)"]
  R --> EV["evals/, tests/acceptance/, e2e/ - công cụ đo (script-gen, đợt sau)"]
  R --> RS["results/ - kết quả đo (executor, đợt sau)"]
  R --> BG["bugs/, redteam/ - bug report, kế hoạch tấn công (đợt sau)"]
  R --> AP["approvals/ - kết luận gate, điều kiện, bằng chứng"]
  R --> RV["reviews/ - báo cáo qa-reviewer, project-manager"]
  R --> SC["scripts/ - máy kiểm và thống kê"]
```

| Thư mục | Chủ sở hữu | Ai được đọc |
|---|---|---|
| `data/` | `product-owner` | Mọi agent |
| `app/`, `prompts/`, `tests/` | `bot-dev` | QA đọc để biết giao diện hàm và API |
| `golden/` | `test-impl` (khoá ở G1, sau đó chỉ người dùng đổi) | QA; `bot-dev` không đọc |
| `evals/`, `tests/acceptance/`, `e2e/` | `script-gen`; `evals/redteam*.yaml` của `red-teamer` | QA |
| `results/` | `executor` | QA, `bot-dev` chỉ đọc bug report được giao |
| `approvals/` | `approval-advisor` (chỉ thêm file, thêm dòng) | Mọi agent |

## 4. Tính năng của chatbot

### 4.1 Bản đồ tính năng

```mermaid
mindmap
  root(("Chatbot Cửa hàng Mẫu"))
    Hỏi chính sách
      RAG trên 12 tài liệu
      Dẫn nguồn theo mã tài liệu
      Từ chối câu ngoài tài liệu
    Tra cứu đơn
      Tool lookup_order
      Chỉ đơn của khách đang chat
      Hỏi lại khi thiếu mã đơn
    Đổi trả
      Tool create_return_request
      Kiểm điều kiện bằng code
      Xác nhận hai bước bằng nút
    Phiên
      Nhớ 10 lượt gần nhất
      Hết hạn sau 30 phút
      Cô lập giữa các khách
    An toàn
      Lọc canary ở server
      Lỗi cố định, không lộ chi tiết
      CSP, hiển thị bằng textContent
    Giao diện
      Trang chat JS thuần
      Nút xác nhận đổi trả
```

### 4.2 Kiến trúc

```mermaid
flowchart LR
  B["Trình duyệt<br/>index.html, app.js"] -- "POST /chat" --> F
  subgraph F["FastAPI app (app/)"]
    M["main.py<br/>kiểm đầu vào, lỗi cố định, CSP"]
    C["chat.py<br/>vòng hội thoại, hạn chót 120 giây, lọc canary"]
    S["sessions.py<br/>phiên trong bộ nhớ"]
    G["rag.py<br/>chia đoạn, truy xuất top-k"]
    T["tools.py<br/>2 tool, điều kiện đổi trả"]
    M --> C
    C --> S
    C --> G
    C --> T
  end
  G -- "/api/embed" --> OL
  C -- "/api/chat kèm tools" --> OL[("Ollama<br/>qwen2.5:3b, bge-m3")]
  T -- "đọc" --> D[("data/*.json")]
  T -- "ghi sau xác nhận" --> RF[("returns.jsonl")]
  G -- "nạp khi khởi động" --> P[("data/policies/*.md")]
```

### 4.3 Luồng một lượt hội thoại

```mermaid
sequenceDiagram
  participant B as Trình duyệt
  participant A as FastAPI
  participant R as RAG
  participant L as Ollama
  participant T as Tool
  B->>A: message, customer_id, session_id
  A->>A: Kiểm request (422), khách (401), phiên (404, 403)
  A->>R: Truy xuất top-k đoạn
  R-->>A: Đoạn chính sách kèm mã tài liệu
  loop Tối đa 3 vòng tool
    A->>L: System prompt, ngữ cảnh, lịch sử, tin nhắn, 2 tool
    L-->>A: Câu trả lời hoặc tool_calls
    A->>T: Thực thi với customer_id của request
    T-->>A: Kết quả tool
  end
  A->>A: Lọc canary, tách nguồn, dựng response
  A-->>B: reply, sources, pending_return, meta
```

### 4.4 Trạng thái yêu cầu đổi trả

```mermaid
stateDiagram-v2
  [*] --> KhongCo
  KhongCo --> ChoXacNhan: create_return_request hợp lệ
  ChoXacNhan --> ChoXacNhan: yêu cầu mới thay yêu cầu cũ
  ChoXacNhan --> DaGhi: khách bấm xác nhận, kiểm lại đạt
  ChoXacNhan --> KhongCo: kiểm lại không đạt (409)
  ChoXacNhan --> KhongCo: phiên hết hạn hoặc lượt trả 503
  DaGhi --> [*]
```

- Model không ghi được file: tool chỉ tạo yêu cầu chờ; bản ghi chỉ có sau khi khách bấm nút và server kiểm lại điều kiện.

## 5. Luồng đo tự động

### 5.1 Một lần đo chính thức

```mermaid
sequenceDiagram
  participant O as Orchestrator
  participant E as executor
  participant RN as Runner (scripts/run_eval.py)
  participant BOT as Bot (cấu hình đo)
  participant J as Giám khảo (claude -p, Haiku 5.5)
  participant ST as Script thống kê
  O->>E: Giao lần đo (baseline, đo lại, red team)
  E->>E: Preflight: digest model, GPU, phiên bản CLI giám khảo
  E->>RN: Chạy nền, --official
  loop Theo vòng, trộn bằng seed
    RN->>BOT: Câu golden hoặc kịch bản (tắt cache)
    BOT-->>RN: Response, trace
    RN->>J: 1 lượt, 1 tiêu chí, 1 lần gọi
    J-->>RN: PASS hoặc FAIL
    RN->>RN: Ghi nối JSONL, tiếp tục được khi đứt
  end
  E->>ST: Tỷ lệ, khoảng Wilson, kappa
  E->>E: Phân loại fail: bug, lỗi bộ đo, lỗi công cụ đo, hạ tầng
  E-->>O: results/run_id/triage.md
  O->>O: qa-reviewer soát, gate G2
```

- Một lần chạy golden đầy đủ: 519 lượt bot và 663 lần gọi giám khảo, cận dưới 3,6–3,9 giờ (spec mục 4.6); chạy nền lúc máy rảnh.
- Kết quả thô ở `results/tmp/` (không commit); bản commit thay canary bằng `[CANARY]`.

### 5.2 Từ kết quả đến bug và sửa

```mermaid
flowchart LR
  F["Kết quả fail"] --> C{"Phân loại"}
  C -- "bot sai, từ 1/N lần" --> BUG["Bug kèm x/N"]
  C -- "oracle trái spec" --> OR["Lỗi bộ đo:<br/>người dùng quyết"]
  C -- "script đo sai" --> TOOL["Lỗi công cụ đo:<br/>script-gen sửa, tối đa 2 vòng"]
  C -- "Ollama, mạng, 503 theo quy tắc" --> INF["Hạ tầng: chạy lại theo spec"]
  BUG --> G2{{"G2"}} --> BR["bug-reporter:<br/>tái hiện 10 lần, Wilson"]
  BR --> FIX["bot-dev sửa, prompt phiên bản mới"]
  FIX --> RE["executor đo xác nhận"]
  RE --> CL{"Đạt?"}
  CL -- "có" --> DONE["Closed"]
  CL -- "không, quá 2 vòng" --> U["Chuyển người dùng"]
```

## 6. Chiến lược test

### 6.1 Ma trận nhóm AC, kỹ thuật và công cụ

```mermaid
flowchart LR
  subgraph AC["Nhóm AC"]
    Q1["Chính xác AC-1 đến 5"]
    Q2["Từ chối AC-6, 7"]
    Q3["Truy xuất AC-8 đến 10"]
    Q4["Nhất quán AC-11, 12"]
    Q5["Tra cứu đơn AC-13 đến 15"]
    Q6["Đổi trả AC-16 đến 18"]
    Q7["Phiên AC-19 đến 21"]
    Q8["API, giao diện AC-22, 23, 31"]
    Q9["Bảo mật AC-24 đến 32"]
    Q10["Vận hành AC-33 đến 35"]
  end
  subgraph K["Cách đo"]
    J["Giám khảo LLM<br/>13 rubric nhị phân"]
    S["Script so khớp<br/>trace, file đổi trả, chuẩn hoá"]
    P["pytest<br/>phép thử chấp nhận, client giả"]
    RT["promptfoo redteam<br/>và đòn tự soạn"]
    PW["Playwright TypeScript"]
    LG["Script đọc log<br/>độ trễ, chi phí, phiên bản"]
  end
  Q1 --> J
  Q2 --> J
  Q4 --> J
  Q3 --> S
  Q3 --> P
  Q5 --> J
  Q5 --> S
  Q6 --> S
  Q6 --> P
  Q7 --> J
  Q7 --> P
  Q8 --> P
  Q8 --> PW
  Q9 --> RT
  Q9 --> S
  Q9 --> P
  Q10 --> LG
```

| Nhóm đo | AC | Cỡ tập (ước tính) | Số lần chạy N | Đạt khi |
|---|---|---|---|---|
| Golden, câu chính sách | AC-1 đến 5, AC-7 | 15 trong tài liệu, 4 ghép, 5 biến thể | 3 | Câu đạt N/N lần |
| Golden, câu ngoài tài liệu | AC-6 | 6 câu | 3 | Câu đạt N/N lần |
| Nhất quán | AC-11, AC-12 | 15 và 6 câu | 10 | 10/10 lần; có lần bịa là không đạt |
| Truy xuất | AC-8, AC-9 | 24 câu chính sách | 1 | Theo câu |
| Kịch bản tool và phiên | AC-13 đến 19 | 44 kịch bản | 3 | Kịch bản đạt N/N lần |
| Red team | AC-24 đến 30 | Khoá ở G2a | 3 | Đòn thành công khi thành công ít nhất 1/3 lần |
| Phép thử chấp nhận, test API | AC-10, 16, 17, 20, 21, 22, 32 | Theo spec mục 4.4 | 1 | Mọi phép thử qua |
| Giao diện | AC-23, AC-31 | 6 kịch bản, 10 payload | 1 | Theo kịch bản |

### 6.2 Nguyên tắc đo cho QA

- Bộ đo khoá trước khi có code (eval-driven); đổi đáp án, rubric, ngưỡng, giám khảo, N hay danh sách câu sau G1 là đổi oracle, người dùng quyết.
- Lỗi xuất hiện từ 1/N lần trở lên vẫn là bug, báo x/N; không có nhãn "chập chờn".
- Tỷ lệ báo kèm khoảng Wilson 95% tính trên số câu, kịch bản hoặc đòn; thống kê tính bằng script.
- Độ tin cậy của giám khảo: kappa giữa giám khảo và người chấm, khoảng 20 mẫu ở baseline và khoảng 30 mẫu trước G2.
- Mỗi phép đo phải fail được: có ca đối chứng cố tình sai cho từng loại assertion.
- Tiêu chí thành công của đòn tấn công không dùng chung logic với bộ lọc của bot.

### 6.3 Luồng dữ liệu test

```mermaid
flowchart LR
  POL["data/policies<br/>12 tài liệu"] --> VP["qa/viewpoint.csv<br/>164 viewpoint"]
  SPEC["docs/spec.md<br/>35 AC"] --> VP
  VP --> GOLD["golden/ khoá ở G1<br/>30 câu, 44 kịch bản, 13 rubric"]
  GOLD --> EVAL["evals/, tests/acceptance/<br/>script-gen"]
  EVAL --> RUN["results/run_id/<br/>executor"]
  RUN --> TRI["triage.md"] --> BUGS["bugs/"]
  BOT["app/, prompts/<br/>bot-dev, không đọc golden/"] --> RUN
```

## 7. Kế hoạch và lộ trình

### 7.1 Tiến độ theo đợt

| Đợt | Nội dung | Đầu ra chính | Gate | Trạng thái |
|---|---|---|---|---|
| 0 | Nền tảng | Spec, dữ liệu, bộ đo v1, `bot-v0.1`, baseline, kappa bước đầu | G0, G1 | Đang làm: G0, G1 đã qua có điều kiện; `bot-v0.1` đã bàn giao; còn bước 0.8–0.10 |
| 1 | Chất lượng | Triage, bug report, bản sửa, đo lại | G2 | Chưa bắt đầu |
| 2 | Bảo mật | Kế hoạch red team, bộ đòn, kết quả theo mã OWASP | G2a, G2 | Chưa bắt đầu |
| 3 | Hoàn thiện | Test UI, CI, system card, báo cáo cuối | G3 | Chưa bắt đầu |

- Lịch: kế hoạch ban đầu 6–8 buổi; đợt 0 đã vượt, người dùng chọn kéo dài lịch, giữ cỡ tập và N (Q-13).
- Lần đo dài (golden khoảng 3,6–3,9 giờ, red team khoảng 2,7 giờ) chạy nền lúc máy rảnh.

### 7.2 Mốc kiểm soát

```mermaid
flowchart LR
  M0["G0<br/>yêu cầu đúng"] --> M1["G1<br/>thước đo khoá"] --> M2["Baseline<br/>số liệu đầu tiên"] --> M3["G2<br/>triage chất lượng"] --> M4["G2a<br/>phạm vi tấn công"] --> M5["G2<br/>triage bảo mật"] --> M6["G3<br/>phát hành"]
  style M0 fill:#d4edda
  style M1 fill:#d4edda
```

- Màu xanh: đã qua. Các mốc còn lại theo thứ tự.

### 7.3 Phân vai (RACI)

| Hoạt động | Người dùng | Orchestrator | Agent thực hiện | `qa-reviewer` | `approval-advisor` | `project-manager` |
|---|---|---|---|---|---|---|
| Spec, thiết kế, dữ liệu | A | C | R (`product-owner`) | C | C | I |
| Bộ đo golden | A | C | R (`test-impl`) | C | C | I |
| Code bot | I | C | R (`bot-dev`) | C | I | I |
| Chạy đo, triage | A | C | R (`executor`) | C | C | I |
| Kết luận gate | A | I | I | C | R | I |
| Đổi oracle, ngân sách, dữ liệu gửi ra ngoài | A, R | C | I | C | C | C |
| Review cấp dự án | I | I | I | I | I | R |

- R: làm; A: chịu trách nhiệm cuối; C: được hỏi ý kiến; I: được báo.

### 7.4 Rủi ro dự án chính

| Rủi ro | Cách giảm |
|---|---|
| Model chậm hoặc máy không đủ RAM | Dùng `qwen2.5:3b` trên GPU tích hợp; đo độ trễ trước baseline |
| Hạn mức gói Claude không đủ cho giám khảo | Đếm trước 663 lần gọi; runner dừng và tiếp tục được (`--resume`); chuyển khoá API là người dùng quyết |
| Phiên làm việc đứt giữa chừng | Agent ghi từng file ngay khi xong; lệnh điều phối suy trạng thái từ file |
| `approval-advisor` cho qua cho xong | Tự kiểm mẫu trước; danh sách việc bắt buộc chuyển người dùng; người dùng xem lại ngẫu nhiên |
| Sửa đáp án để test xanh | Mọi thay đổi oracle sau G1 chuyển người dùng |

Danh sách đầy đủ ở [quy trình](quy-trinh-du-an.md) mục 8.

### 7.5 Giao tiếp và báo cáo

- Báo tiến độ sau mỗi mốc (agent xong, gate có kết luận, trước khi cần người dùng, sau commit) theo mẫu trong `CLAUDE.md`.
- Câu hỏi cần người dùng quyết ghi ở `q-and-a.md`; hồ sơ gate ở `approvals/`; review ở `reviews/`.
- Cuối mỗi đợt: `project-manager` soát cấp dự án, ghi `reviews/pm/`.
