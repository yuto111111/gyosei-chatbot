import os # OSの環境変数を扱うためのモジュールを呼び出す。
import vertexai # Google Vertex AIを使用するためのモジュールを呼び出す。
from dotenv import load_dotenv  # .env読み込み
from vertexai.generative_models import GenerativeModel, SafetySetting, HarmCategory, HarmBlockThreshold # Vertex AIの生成モデルを使用するためのモジュールを呼び出す。
load_dotenv() # .envファイルを読み込む
GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID") # .envファイルに記載されているGoogle CloudのプロジェクトIDをOSの環境変数として格納する。

def generate_answer(context, question):
    vertexai.init(project=GCP_PROJECT_ID, location="asia-northeast1") # Google Vertex AIを初期化する。引数は、プロジェクトIDとロケーションを指定する。
    safety_settings = [ # 生成するコンテンツの安全性を確保するための設定。HarmCategoryは、生成するコンテンツの有害なカテゴリを指定するための列挙型。HarmBlockThresholdは、有害なカテゴリに対してどの程度ブロックするかを指定するための列挙型。
        SafetySetting(
            category=HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
            threshold=HarmBlockThreshold.BLOCK_NONE
        ),
        SafetySetting(
            category=HarmCategory.HARM_CATEGORY_HATE_SPEECH,
            threshold=HarmBlockThreshold.BLOCK_NONE
        ),
        SafetySetting(
            category=HarmCategory.HARM_CATEGORY_HARASSMENT,
            threshold=HarmBlockThreshold.BLOCK_NONE
        ),
        SafetySetting(
            category=HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
            threshold=HarmBlockThreshold.BLOCK_NONE
        )
    ]
    context_text = "\n".join([chunk["content"] for chunk in context]) # 引数で渡されたコンテキストをテキスト形式に変換する。引数のcontextは、def search_documents(vector,match_count=5):から取得した類似ドキュメントのリスト。chunk["content"]は、類似ドキュメントのテキスト部分を取得するための表記。
    prompt = f"""
    あなたは行政手続きの案内AIです。
    以下の資料をもとに質問に回答してください。
    資料に書いていないことは回答しないでください。
    回答はMarkdown形式で書いてください。
    最後に出典のファイル名を記載してください。

    【資料】
    {context_text}

    【質問】
    {question}
    """
    model = GenerativeModel("gemini-2.5-flash") # Google Vertex AIの生成モデルを指定する。引数は、使用するモデルの名前を指定する。
    response = model.generate_content(prompt, safety_settings=safety_settings) # 生成モデルにプロンプトと安全設定を渡して、回答を生成する。
    return response.text # 生成された回答を返す。