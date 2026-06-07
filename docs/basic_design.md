# 基本設計書
<!-- Excel基本設計書（v1.0）をもとに生成したMD版です -->
<!-- 対応する要件定義書：requirements.md（v1.0） -->
<!-- 対応するPROJECT.md：PROJECT.md（v1.0） -->

## ドキュメント情報

| 項目 | 内容 |
|------|------|
| プロジェクト名 | 行政手続きAIアシスタント（住民向けチャットボット） |
| バージョン | 1.0 |
| ステータス | ドラフト |
| 対応する要件定義書 | v1.0 |

---

## 1. 画面設計

### 1-1. 画面一覧

| No. | 画面名 | URL | 概要 |
|-----|--------|-----|------|
| UI-01 | チャット画面 | / | 住民が質問を入力しAIの回答を受け取るメイン画面 |
| UI-02 | 管理者画面 | /admin | PDFの取り込みを行う画面（Basic認証付き） |

### 1-2. UI-01 チャット画面 詳細

| 要素 | 仕様 |
|------|------|
| 画面タイトル | 行政手続きAIアシスタント |
| ヘッダー | 行政手続きAIアシスタント |
| 候補チップ | よくある質問の候補ボタンを画面上部に表示する（例：「転入届の手続きは？」「国保の脱退方法」） |
| 質問入力エリア | プレースホルダーテキスト（質問を入力してください）、送信ボタン |
| 回答表示エリア | 吹き出し形式。ユーザーは右・AIは左に表示。Markdown形式のテキストをレンダリングして表示する。出典はリンクとして表示する |
| 会話履歴 | 画面表示：直近10件。AIへの送信：直近5件 |
| フッター | 免責事項（この回答は公式PDFをもとにAIが生成したものです。最新情報・詳細は各窓口にご確認ください） |

### 1-3. UI-02 管理者画面 詳細

| 要素 | 仕様 |
|------|------|
| 画面タイトル | 行政手続きAIアシスタント 管理者画面 |
| ヘッダー | 行政手続きAIアシスタント 管理者画面 |
| 認証 | Basic認証。ADMIN_PASSWORDと一致した場合のみアクセス可能 |
| PDF取込エリア | プレースホルダーテキスト（Cloud Storage上のファイル名を入力してください）、取込開始ボタン |
| 取込結果表示エリア | 取込結果をステータスで表示（完了：緑 / 処理中：青 / エラー：赤） |
| 取込済みPDF表示エリア | ファイル名・チャンク数・取込日時・ステータスを直近10件一覧表示 |

### 1-4. 画面レイアウト（縦方向の並び順）

**チャット画面**
```
ヘッダー
候補チップ（よくある質問）
会話エリア（チャット履歴・Markdownレンダリング・出典リンク）
入力エリア（テキストボックス＋送信ボタン）
フッター（免責事項）
```

**管理者画面**
```
ヘッダー
PDF取込エリア（ファイル名入力＋取込ボタン）
取込結果表示エリア
取込済みPDF一覧（直近10件）
```

---

## 2. API設計

### 2-1. APIエンドポイント一覧

| No. | メソッド | エンドポイント | 概要 | 備考 |
|-----|---------|--------------|------|------|
| API-01 | POST | /api/chat | 住民の質問を受け取りAIの回答を返す | 源内Web連携時はinputs/outputs形式に準拠（2026年3月時点仕様） |
| API-02 | POST | /api/ingest | PDFを取り込みベクトル化してDBに保存する | PDF取込処理 |
| API-03 | GET | /api/health | サーバーの稼働確認 | ヘルスチェック用 |

### 2-2. API-01 チャット（POST /api/chat）

**リクエスト**

| 項目名 | 型 | 必須 | 説明 | 例 |
|--------|----|----|------|-----|
| inputs.question | string | ○ | 住民が入力した質問文 | "転入届に必要な書類は？" |
| inputs.conversation_history | string | × | 過去の会話履歴（直近5件） | "住民：転入届の書類は？\nAI：必要書類は..." |

**リクエスト形式**
```json
{
  "inputs": {
    "question": "転入届に必要な書類は？",
    "conversation_history": "住民：転入届の書類は？\nAI：必要書類は..."
  }
}
```

**レスポンス**

| 項目名 | 型 | 説明 | 例 |
|--------|-----|------|-----|
| outputs | string | Markdown形式の回答文（出典リンクを含む） | "転入届には以下が必要です\n\n**出典：** [転入届案内.pdf]" |
| error | string | エラー発生時のメッセージ（正常時はnull） | null |

**レスポンス形式**
```json
{
  "outputs": "転入届には以下が必要です\n\n**出典：** [転入届案内.pdf]",
  "error": null
}
```

### 2-3. API-02 PDF取込（POST /api/ingest）

**リクエスト**

| 項目名 | 型 | 必須 | 説明 | 例 |
|--------|----|----|------|-----|
| file_name | string | ○ | 取り込むPDFのファイル名（Cloud Storage上） | "転入届案内.pdf" |

**レスポンス**

| 項目名 | 型 | 説明 | 例 |
|--------|-----|------|-----|
| status | string | 処理結果（success / error） | "success" |
| chunks | integer | 生成されたチャンク数（0件なら異常） | 12 |
| message | string | 処理結果の説明メッセージ | "12件のチャンクを登録しました" |

---

## 3. データ設計

### 3-1. テーブル一覧

| テーブル名 | 用途 | 備考 |
|-----------|------|------|
| documents | PDFから抽出したチャンクとベクトルを保存する | メインテーブル |
| pdf_files | 取り込んだPDFごとの管理情報を保存する | サブテーブル。管理画面の一覧表示に使用 |

### 3-2. documentsテーブル カラム定義

| カラム名 | データ型 | 必須 | 説明 |
|---------|---------|------|------|
| id | uuid | ○ | 一意のID（自動採番） |
| content | text | ○ | PDFから抽出したテキスト（チャンク単位） |
| embedding | vector(768) | ○ | Vertex AI Embeddingsが生成したベクトル |
| file_name | text | ○ | 元のPDFファイル名 |
| chunk_index | integer | ○ | 同一PDF内でのチャンクの順番 |
| pdf_file_id | integer | ○ | 紐づくpdf_filesテーブルのID |
| created_at | timestamp | ○ | レコード作成日時（自動設定） |

### 3-3. pdf_filesテーブル カラム定義

| カラム名 | データ型 | 必須 | 説明 |
|---------|---------|------|------|
| id | uuid | ○ | 一意のID（自動採番） |
| file_name | text | ○ | PDFファイル名 |
| chunk_count | integer | ○ | 登録されたチャンク数（処理完了後に更新） |
| status | text | ○ | 処理状態（processing / done / error） |
| error_message | text | × | エラー時の理由（正常時はnull） |
| created_at | timestamp | ○ | 取込開始日時（自動設定） |

---

## 4. ディレクトリ構成

```
gyosei-chatbot/
├── docs/
│   ├── PROJECT.md             # Claude Codeへの実装指示書
│   ├── requirements.md        # 要件定義書（MD版）
│   └── basic_design.md        # 基本設計書（MD版）
│
├── frontend/                  # Next.jsフロントエンド
│   ├── app/
│   │   ├── page.tsx           # チャット画面（URL: /）
│   │   ├── layout.tsx         # 共通レイアウト（ヘッダー・フッター）
│   │   └── admin/
│   │       └── page.tsx       # 管理者画面（URL: /admin・Basic認証付き）
│   └── components/
│       ├── ChatWindow.tsx      # チャット表示エリア（Markdownレンダリング）
│       └── InputForm.tsx       # 質問入力フォーム
│
├── backend/                   # FastAPIバックエンド
│   ├── main.py                # FastAPIエントリーポイント・router登録・Basic認証設定
│   ├── routers/
│   │   ├── chat.py            # POST /api/chat（inputs/outputs形式）
│   │   └── ingest.py          # POST /api/ingest
│   ├── services/
│   │   ├── rag.py             # テキスト抽出・チャンク分割・類似検索
│   │   ├── embedding.py       # Vertex AI Embeddingsの呼び出し
│   │   ├── llm.py             # LLM呼び出しを集約（LLM_PROVIDERで切替）
│   │   └── storage.py         # Cloud Storageの操作
│   └── requirements.txt       # Pythonライブラリ一覧
│
└── README.md
```

---

## 5. 処理フロー詳細

> ※ main.pyはアプリ起動時に1回だけ実行される。以下のフローは住民が質問するたびに繰り返す処理を定義している。

### 5-1. 質問回答フロー（RAG処理）

| Step | 処理場所 | 処理内容 | 使用サービス・SDK |
|------|---------|---------|----------------|
| 1 | frontend/components/InputForm.tsx | 住民が質問を入力し送信ボタンを押す | — |
| 2 | frontend/app/page.tsx | POST /api/chat へinputs形式でリクエストを送信 | fetch API |
| 3 | backend/routers/chat.py | リクエストを受け取りrag.pyを呼び出す | FastAPI |
| 4 | backend/services/embedding.py | 質問文をベクトルに変換する | Vertex AI Embeddings SDK |
| 5 | backend/services/rag.py | ベクトルでSupabaseを類似検索する | Supabase Python SDK |
| 6 | backend/services/llm.py | LLM呼び出しを集約。SafetySettings=BLOCK_NONEで呼び出す。LLM_PROVIDERでGemini/Claudeを切り替えられる構造にする | Vertex AI Gemini SDK（切替時：Anthropic SDK） |
| 7 | backend/services/rag.py | 検索結果＋質問をllm.pyに渡し回答と出典を取得する | — |
| 8 | backend/routers/chat.py | outputs・errorをJSONでフロントエンドに返す | FastAPI |
| 9 | frontend/app/page.tsx → components/ChatWindow.tsx | 回答をMarkdownレンダリングして出典リンクとともに表示する | — |

### 5-2. PDF取込フロー

| Step | 処理場所 | 処理内容 | 使用サービス・SDK |
|------|---------|---------|----------------|
| 1 | Cloud Storage | 管理者がPDFをアップロードする | GCPコンソール or gsutil |
| 2 | frontend/app/admin/page.tsx | 管理者がファイル名を入力して取込ボタンを押す | — |
| 3 | frontend/app/admin/page.tsx | POST /api/ingest へリクエストを送信 | fetch API |
| 4 | backend/routers/ingest.py | リクエストを受け取りstorage.pyを呼び出す | FastAPI |
| 5 | backend/services/storage.py | Cloud StorageからPDFを取得する | google-cloud-storage SDK |
| 6 | backend/services/rag.py | PDFからテキストを抽出する | pypdf |
| 7 | backend/services/rag.py | テキストをチャンク（500文字程度）に分割する | — |
| 8 | backend/services/embedding.py | 各チャンクをベクトルに変換する | Vertex AI Embeddings SDK |
| 9 | backend/services/rag.py | チャンク＋ベクトルをSupabaseに保存する | Supabase Python SDK |

---

## 6. 実装上の重要な注意事項（Claude Codeへの指示）

Claude Codeへの実装指示として、以下を必ず守ること。

### LLM関連
- LLMの呼び出しは必ず `backend/services/llm.py` に集約すること
- `llm.py` は環境変数 `LLM_PROVIDER`（デフォルト: `gemini`）でGeminiとClaudeを切り替えられる構造にすること
- GeminiのSafetySettingsは `BLOCK_NONE` に設定すること（行政PDFには禁止・規制の文章が多く、デフォルト設定ではAIが誤判定して回答できない可能性があるため）

### 回答形式
- 回答はMarkdown形式で返すこと
- 出典はMarkdown内に `**出典：** [ファイル名]` の形式で含めること
- フロントエンドではMarkdownをHTMLに変換してレンダリングして表示すること

### API形式（源内仕様準拠）
- API-01のリクエストは `inputs` キーでラップすること（`{"inputs": {"question": "...", "conversation_history": "..."}}`）
- API-01のレスポンスは `outputs` キーで返すこと（`{"outputs": "Markdown形式の回答文", "error": null}`）

### セキュリティ
- APIキー・パスワード類は絶対にコードに直書きしないこと。すべて環境変数から読み込むこと
- 管理画面（/admin）へのアクセスはBasic認証で保護すること（ADMIN_PASSWORDを使用）

### UI
- チャットの回答には必ず出典PDFのファイル名をMarkdown形式で含めること
- フッターには必ず免責事項を表示すること

---

## 7. 未決事項

| No. | 未決事項 | 担当 | 期限 |
|-----|---------|------|------|
| T-01 | サンプルPDFの選定・準備 | | |
| T-02 | 確信度（confidence）の表示機能（本番フェーズで検討） | | |
