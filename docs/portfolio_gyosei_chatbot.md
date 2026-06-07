# 行政手続きAIアシスタント - 実装まとめ

このドキュメントは、行政手続きチャットボット（PoCフェーズ）で実装した内容を記録したものです。  
次のプロジェクトでAIに「この人が何を作れるか」を伝えるための参照資料として使用します。

---

## プロジェクト概要

住民からの行政手続きに関する質問（「転入届に必要な書類は？」「国保の脱退手続きは？」など）に対して、行政PDFをRAGで検索しAIが自然な回答を生成するWebアプリ。

- **開発フェーズ**: PoC（概念実証）
- **目的**: RAGが正しく動くかを最小コストで検証する

---

## 技術スタック

| レイヤー | 採用技術 |
|---------|---------|
| フロントエンド | Next.js 16 (App Router) + TypeScript + Tailwind CSS |
| バックエンド | Python + FastAPI |
| ベクトルDB | Supabase + pgvector |
| Embedding | Vertex AI Embeddings (`text-multilingual-embedding-002`) |
| LLM | Vertex AI Gemini 2.5 Flash |
| ストレージ | Google Cloud Storage |
| インフラ | GCP Cloud Run（フロント・バック両方） |
| レート制限 | slowapi |

---

## ディレクトリ構成

```
gyosei-chatbot/
├── frontend/
│   └── app/
│       ├── page.tsx              # チャット画面
│       ├── layout.tsx            # ヘッダー・フッター共通レイアウト
│       └── api/chat/route.ts     # Next.js API Route（APIキー中継）
├── backend/
│   ├── main.py                   # FastAPIエントリポイント
│   ├── limiter.py                # レート制限設定
│   ├── routers/
│   │   ├── chat.py               # POST /api/chat
│   │   └── ingest.py             # POST /api/ingest
│   └── services/
│       ├── embedding.py          # Vertex AI Embeddingsの呼び出し
│       ├── llm.py                # Gemini呼び出し
│       ├── rag.py                # テキスト抽出・チャンク・類似検索・DB保存
│       └── storage.py            # Cloud StorageからPDF取得
└── docs/
    ├── requirements.md
    ├── basic_design.md
    └── PROJECT.md
```

---

## 実装した機能

### バックエンド（Python / FastAPI）

#### APIエンドポイント

| メソッド | エンドポイント | 内容 |
|---------|--------------|------|
| POST | /api/chat | 質問を受け取りRAG+LLMで回答を返す |
| POST | /api/ingest | PDFを取り込みベクトル化してDBに保存する |
| GET | /api/health | サーバー稼働確認 |

#### セキュリティ・品質管理

- **APIキー認証**: リクエストヘッダー（`x-api-key`）でバックエンドを保護
- **レート制限**: slowapiでIPアドレスごとに20回/分に制限
- **入力バリデーション**:
  - 空白のみの入力を拒否
  - 500文字超の入力を拒否
  - `<` `>` をHTMLエンティティにエスケープしてXSS対策
- **CORSミドルウェア**: ローカル開発用とCloud Run本番URLのみ許可

#### RAG処理フロー（PDF取込）

1. Cloud StorageからPDFをバイト列で取得（`google-cloud-storage`）
2. PyMuPDFでテキスト抽出（ヌル文字除去）
3. 500文字ごとにチャンク分割
4. 各チャンクをVertex AI Embeddingsでベクトル化（768次元）
5. SupabaseのdocumentsテーブルにチャンクとベクトルをINSERT
6. pdf_filesテーブルに取込ステータスを記録（processing → completed）

#### RAG処理フロー（質問回答）

1. 質問文をVertex AI Embeddingsでベクトル化
2. Supabaseの`match_documents` RPC（pgvector類似検索）で上位5件取得
3. 検索結果をコンテキストとしてGemini 2.5 Flashに渡す
4. システムプロンプトで「資料に書いていないことは答えない」「Markdown形式で回答」「出典を記載」を指示
5. GeminiのSafetySettingsをすべて`BLOCK_NONE`に設定（行政文書の規制記述が誤判定されないよう）

#### データ設計（Supabase）

**documentsテーブル**

| カラム | 型 | 説明 |
|-------|-----|------|
| id | uuid | 自動採番 |
| content | text | PDFから抽出したテキスト（チャンク単位） |
| embedding | vector(768) | Vertex AI Embeddingsのベクトル |
| file_name | text | 元のPDFファイル名 |
| chunk_index | integer | 同一PDF内のチャンク順番 |
| pdf_file_id | integer | pdf_filesテーブルのID（外部キー） |
| created_at | timestamp | 自動設定 |

**pdf_filesテーブル**

| カラム | 型 | 説明 |
|-------|-----|------|
| id | uuid | 自動採番 |
| file_name | text | PDFファイル名 |
| chunk_count | integer | 登録チャンク数（完了後に更新） |
| status | text | processing / completed / error |
| error_message | text | エラー時のみ記録 |
| created_at | timestamp | 自動設定 |

---

### フロントエンド（Next.js / TypeScript）

#### チャット画面（`app/page.tsx`）

- `useState` で会話履歴・入力値・ローディング状態を管理
- よくある質問の候補チップ（クリックで入力欄に自動セット）
- 吹き出し形式のチャットUI（ユーザー：右・青 / AI：左・グレー）
- AIの回答を`react-markdown`でMarkdownレンダリング
- AIの回答にコピーボタンを実装（`navigator.clipboard.writeText`）
- 「最初からやり直す」ボタンで会話履歴をリセット
- 送信中は入力・送信ボタンを無効化（二重送信防止）
- Enterキーで送信可能
- エラーメッセージをAIの吹き出しとして表示

#### 共通レイアウト（`app/layout.tsx`）

- ヘッダー（アプリ名）
- フッター（免責事項テキスト）
- `<html lang="ja">` で日本語ページとして設定

#### Next.js API Route（`app/api/chat/route.ts`）

- クライアントサイドにAPIキーを露出させないための中継レイヤー
- `process.env.API_KEY` をサーバーサイドで読み込みバックエンドのヘッダーに付与
- `process.env.BACKEND_URL` でデプロイ先URLを切り替え（未設定時はlocalhost:8000にフォールバック）
- Next.js App RouterのPOSTメソッドハンドラとして実装

---

## インフラ・デプロイ

- フロントエンド・バックエンドともにDockerfileを作成し**Google Cloud Run**にデプロイ
- `.dockerignore` でvenvや.nextのビルド成果物を除外
- 環境変数は`.env`（バックエンド）・`.env.local`（フロントエンド）で管理
- GCPサービスアカウントキー（JSONファイル）でVertex AI・Cloud Storageの認証

---

## 実装パターン・設計上の判断

- **LangChain不使用**: 各SDK（Vertex AI SDK / Supabase SDK）を直接呼び出すことでブラックボックスをなくし、動作を完全に把握できる構成にした
- **LLM呼び出しの集約**: `services/llm.py` に集約し、将来的にGemini→Claudeへの切り替えを容易にする設計
- **APIキー中継パターン**: Next.jsのAPI Routeを中継層として使い、ブラウザのソースコードにAPIキーが見えないようにした
- **SafetySettings=BLOCK_NONE**: 行政文書には禁止・規制の記述が多く、デフォルト設定ではGeminiが誤判定して回答できない問題があるため、セーフティフィルターを無効化してシステムプロンプトで品質管理する方針にした
- **チャンク保存の分割コミット**: pdf_filesテーブルに先にレコードを作成（status=processing）し、全チャンク保存後にstatus=completedに更新する2段階コミット方式

---

## 使用ライブラリ（主要）

**バックエンド（Python）**

| ライブラリ | 用途 |
|-----------|------|
| fastapi | APIサーバー |
| uvicorn | ASGIサーバー |
| pydantic | リクエストボディのバリデーション |
| python-dotenv | 環境変数管理 |
| google-cloud-storage | Cloud StorageからPDF取得 |
| google-cloud-aiplatform | Vertex AI Embeddings / Gemini |
| supabase | Supabaseクライアント |
| PyMuPDF（fitz） | PDFテキスト抽出 |
| slowapi | レート制限 |

**フロントエンド（Node.js）**

| ライブラリ | 用途 |
|-----------|------|
| next 16 | フレームワーク（App Router） |
| react 19 | UIライブラリ |
| react-markdown | MarkdownをHTMLにレンダリング |
| tailwindcss 4 | スタイリング |
| @tailwindcss/typography | Markdownのタイポグラフィスタイル |

---

## 環境変数一覧

| 変数名 | 用途 | 設定場所 |
|--------|------|---------|
| GCP_PROJECT_ID | GCPプロジェクトID | バックエンド .env |
| BUCKET_NAME | Cloud StorageバケットID | バックエンド .env |
| SUPABASE_URL | SupabaseプロジェクトURL | バックエンド .env |
| SUPABASE_KEY | Supabase APIキー | バックエンド .env |
| API_KEY | フロント→バック間の認証キー | バック .env / フロント .env.local |
| BACKEND_URL | バックエンドのURL | フロントエンド .env.local |
| GOOGLE_APPLICATION_CREDENTIALS | GCPサービスアカウントJSONのパス | バックエンド .env |
