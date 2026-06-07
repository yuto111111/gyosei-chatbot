# PROJECT.md
<!-- このファイルはClaude Codeへの実装指示書です -->
<!-- 実装を開始する前に必ずこのファイルを読んでください -->

---

## 1. プロジェクト概要

### このアプリは何か

行政手続きAIアシスタント（住民向けチャットボット）です。

「転入届に必要な書類は？」「国民健康保険の脱退手続きは？」などの住民からの質問に対して、行政PDFドキュメントをRAGで検索し、Vertex AI Geminiが自然な回答文を生成して返すWebアプリです。

### 開発フェーズ

現在はPoCフェーズ（概念実証）です。RAGが正しく動くかを最小コストで検証することが目的です。

### PoCの完了条件

- サンプルPDF 3枚以上を取り込めること
- 質問5問中4問以上で正しい回答が返ること
- GCPのURLからブラウザでアクセスできること

---

## 2. 技術スタック

| レイヤー | 採用技術 | 補足 |
|---------|---------|------|
| フロントエンド | Next.js | Cloud Runにデプロイ |
| バックエンド | Python / FastAPI | Cloud Runにデプロイ |
| ベクトルDB | Supabase + pgvector | 外部SaaS（supabase.com） |
| RAGフレームワーク | なし | 各SDK直接利用。LangChain等は不採用 |
| Embedding | Vertex AI Embeddings | GCP |
| LLM | Vertex AI Gemini | GCP。PoCの精度次第でClaudeへの切替を検討 |
| ストレージ | Cloud Storage | 行政PDFの格納 |
| インフラ | GCP / Cloud Run | |

---

## 3. ディレクトリ構成

以下の構成でファイルを作成してください。この構成から外れないようにしてください。

```
gyosei-chatbot/
├── docs/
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
│       ├── ChatWindow.tsx      # チャット表示エリア
│       └── InputForm.tsx       # 質問入力フォーム
│
├── backend/                   # FastAPIバックエンド
│   ├── main.py                # FastAPIエントリーポイント・router登録・Basic認証設定
│   ├── routers/
│   │   ├── chat.py            # POST /api/chat
│   │   └── ingest.py          # POST /api/ingest
│   ├── services/
│   │   ├── rag.py             # テキスト抽出・チャンク分割・類似検索
│   │   ├── embedding.py       # Vertex AI Embeddingsの呼び出し
│   │   ├── llm.py             # LLM呼び出しを集約（Gemini/Claude切替対応）
│   │   └── storage.py         # Cloud Storageの操作
│   └── requirements.txt       # Pythonライブラリ一覧
│
└── README.md
```

---

## 4. 機能要件

### PoCで実装する機能（スコープ内）

| No. | 機能名 | 概要 |
|-----|--------|------|
| F-01 | メッセージ送受信 | 住民がテキストで質問を入力しAIの回答を受け取る。会話履歴を送信できる |
| F-02 | 会話履歴表示 | 直近10件を画面表示し、直近5件をAIに送信する |
| F-03 | PDF取込 | 行政PDFをシステムに取り込みテキスト抽出・ベクトル化する |
| F-04 | 類似文書検索 | 質問に近い内容のPDF文書をベクトルDBから検索する |
| F-05 | Vertex AI Gemini連携 | 検索結果をもとにGeminiが自然な回答文を生成する。回答はMarkdown形式。出典をMarkdown内リンクとして含める |
| F-07 | 管理者用画面 | 管理者がPDFファイル名を入力して取込ボタンを押しingest APIを呼び出す画面。Basic認証付き |
| F-11 | SafetySettings制御 | GeminiのSafetySettingsをBLOCK_NONEに設定しシステムプロンプトで品質管理する |

### 実装しない機能（スコープ外）

- ログイン認証（本格的な認証・権限管理）
- 多言語対応
- スマホ専用UI
- エラー監視
- 負荷テスト

---

## 5. API設計

### API一覧

| メソッド | エンドポイント | 概要 |
|---------|--------------|------|
| POST | /api/chat | 住民の質問を受け取りAIの回答を返す |
| POST | /api/ingest | PDFを取り込みベクトル化してDBに保存する |
| GET | /api/health | サーバーの稼働確認 |

### POST /api/chat

源内Web連携時はinputs/outputs形式に準拠（2026年3月時点仕様）

**リクエスト**
```json
{
  "inputs": {
    "question": "転入届に必要な書類は？",
    "conversation_history": "住民：転入届の書類は？\nAI：必要書類は..."
  }
}
```

**レスポンス**
```json
{
  "outputs": "転入届には以下が必要です\n\n**出典：** [転入届案内.pdf]",
  "error": null
}
```

### POST /api/ingest

**リクエスト**
```json
{
  "file_name": "転入届案内.pdf"
}
```

**レスポンス**
```json
{
  "status": "success",
  "chunks": 12,
  "message": "12件のチャンクを登録しました"
}
```

---

## 6. データ設計（Supabase）

### documentsテーブル

| カラム名 | 型 | 必須 | 説明 |
|---------|-----|------|------|
| id | uuid | ○ | 一意のID（自動採番） |
| content | text | ○ | PDFから抽出したテキスト（チャンク単位） |
| embedding | vector(768) | ○ | Vertex AI Embeddingsが生成したベクトル |
| file_name | text | ○ | 元のPDFファイル名 |
| chunk_index | integer | ○ | 同一PDF内でのチャンクの順番 |
| pdf_file_id | integer | ○ | 紐づくpdf_filesテーブルのID |
| created_at | timestamp | ○ | レコード作成日時（自動設定） |

### pdf_filesテーブル

| カラム名 | 型 | 必須 | 説明 |
|---------|-----|------|------|
| id | uuid | ○ | 一意のID（自動採番） |
| file_name | text | ○ | PDFファイル名 |
| chunk_count | integer | ○ | 登録されたチャンク数 |
| status | text | ○ | 処理状態（processing / done / error） |
| error_message | text | × | エラー時の理由（正常時はnull） |
| created_at | timestamp | ○ | 取込開始日時（自動設定） |

---

## 7. 処理フロー

### 質問回答フロー（RAG処理）

> ※ main.pyはアプリ起動時に1回だけ実行される。以下は住民が質問するたびに繰り返す処理。

| Step | 処理場所 | 処理内容 | 使用SDK |
|------|---------|---------|--------|
| 1 | frontend/components/InputForm.tsx | 住民が質問を入力し送信ボタンを押す | — |
| 2 | frontend/app/page.tsx | POST /api/chat へリクエストを送信 | fetch API |
| 3 | backend/routers/chat.py | リクエストを受け取りrag.pyを呼び出す | FastAPI |
| 4 | backend/services/embedding.py | 質問文をベクトルに変換する | Vertex AI Embeddings SDK |
| 5 | backend/services/rag.py | ベクトルでSupabaseを類似検索する | Supabase Python SDK |
| 6 | backend/services/llm.py | LLM呼び出しを集約。SafetySettings=BLOCK_NONEで呼び出す | Vertex AI Gemini SDK |
| 7 | backend/services/rag.py | 検索結果＋質問をllm.pyに渡し回答と出典を取得する | — |
| 8 | backend/routers/chat.py | outputs・errorをJSONでフロントエンドに返す | FastAPI |
| 9 | frontend/app/page.tsx → ChatWindow.tsx | 回答と出典をMarkdownレンダリングして表示する | — |

### PDF取込フロー

| Step | 処理場所 | 処理内容 | 使用SDK |
|------|---------|---------|--------|
| 1 | Cloud Storage | 管理者がPDFをアップロードする | GCPコンソール |
| 2 | frontend/app/admin/page.tsx | 管理者がファイル名を入力して取込ボタンを押す | — |
| 3 | frontend/app/admin/page.tsx | POST /api/ingest へリクエストを送信 | fetch API |
| 4 | backend/routers/ingest.py | リクエストを受け取りstorage.pyを呼び出す | FastAPI |
| 5 | backend/services/storage.py | Cloud StorageからPDFを取得する | google-cloud-storage SDK |
| 6 | backend/services/rag.py | PDFからテキストを抽出する | pypdf |
| 7 | backend/services/rag.py | テキストをチャンク（500文字程度）に分割する | — |
| 8 | backend/services/embedding.py | 各チャンクをベクトルに変換する | Vertex AI Embeddings SDK |
| 9 | backend/services/rag.py | チャンク＋ベクトルをSupabaseに保存する | Supabase Python SDK |

---

## 8. 環境変数

以下の環境変数を使用します。コードへの直書きは禁止です。

| 変数名 | 用途 | 設定場所 |
|--------|------|---------|
| GCP_PROJECT_ID | GCPプロジェクトID | 環境変数 |
| BUCKET_NAME | Cloud StorageバケットID | 環境変数 |
| COLLECTION_NAME | ベクトルDBコレクション名 | 環境変数 |
| LLM_PROVIDER | 使用するLLM（gemini or claude）デフォルト：gemini | 環境変数 |
| ADMIN_PASSWORD | 管理画面Basic認証パスワード | GCP Secret Manager |
| SUPABASE_URL | SupabaseプロジェクトのURL | GCP Secret Manager |
| SUPABASE_KEY | Supabase APIキー | GCP Secret Manager |

---

## 9. 画面設計

### UI-01 チャット画面（URL: /）

```
ヘッダー（行政手続きAIアシスタント）
候補チップ（よくある質問ボタン）
会話エリア（吹き出し形式・ユーザー右・AI左・Markdownレンダリング・出典リンク表示）
入力エリア（テキストボックス＋送信ボタン・プレースホルダー：「質問を入力してください」）
フッター（免責事項：「この回答は公式PDFをもとにAIが生成したものです。最新情報・詳細は各窓口にご確認ください」）
```

### UI-02 管理者画面（URL: /admin・Basic認証付き）

```
ヘッダー（行政手続きAIアシスタント 管理者画面）
PDF取込エリア（ファイル名入力・プレースホルダー：「Cloud Storage上のファイル名を入力してください」・取込ボタン）
取込結果表示エリア（完了：緑 / 処理中：青 / エラー：赤）
取込済みPDF一覧（直近10件・ファイル名・チャンク数・取込日時・ステータス）
```

---

## 10. 実装上の絶対ルール

Claude Codeは以下のルールを必ず守ること。

### LLM関連
- LLMの呼び出しは必ず `backend/services/llm.py` に集約すること
- `llm.py` は環境変数 `LLM_PROVIDER`（デフォルト: `gemini`）でGeminiとClaudeを切り替えられる構造にすること
- GeminiのSafetySettingsは `BLOCK_NONE` に設定すること（行政PDFには禁止・規制の文章が多く、デフォルト設定ではAIが誤判定して回答できない可能性があるため）

### 回答形式
- 回答は必ずMarkdown形式で返すこと
- 出典はMarkdown内に `**出典：** [ファイル名]` の形式で含めること
- フロントエンドではMarkdownをHTMLに変換してレンダリングして表示すること

### セキュリティ
- APIキー・パスワード類は絶対にコードに直書きしないこと。すべて環境変数から読み込むこと
- 管理画面（/admin）へのアクセスはBasic認証で保護すること（ADMIN_PASSWORDを使用）

### UI
- チャットの回答には必ず出典PDFのファイル名をMarkdown形式で含めること
- フッターには必ず免責事項を表示すること

### 実装順序
Phase 2（バックエンド）→ Phase 3（フロントエンド）→ Phase 4（デプロイ）の順で実装すること。
フェーズをまたいだ実装は行わないこと。

---

## 11. 実装フェーズ

### Phase 2：バックエンド実装

1. 環境構築・GCP設定
2. PDF取込機能実装（storage.py・rag.py）
3. Embedding処理実装（embedding.py）
4. RAG検索・llm.py実装
5. FastAPI エンドポイント実装（routers/chat.py・ingest.py）

### Phase 3：フロントエンド実装

1. チャット画面実装（page.tsx・ChatWindow.tsx・InputForm.tsx）
2. 差別化機能実装（候補チップ・出典表示・免責事項）
3. 管理者画面実装（admin/page.tsx）
4. フロント↔バックエンド接続確認

### Phase 4：デプロイ・検証

1. GCPデプロイ（Cloud Run）
2. 動作検証・精度テスト（質問5問）
3. 修正・調整

---

## 12. 非機能要件

| 項目 | 要件 |
|------|------|
| 応答時間 | 質問送信から回答表示まで10秒以内（PoC目標） |
| 同時接続数 | 最大5名程度（PoC期間中） |
| 稼働時間 | 業務時間内（9:00〜18:00）を基本とする |
| 通信 | HTTPS通信を使用する |
| 個人情報 | PoC期間中は個人情報を含む質問は対象外とする |
