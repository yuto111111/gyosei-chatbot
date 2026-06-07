from pydantic import BaseModel #データの型チェックを行うライブラリからリクエストボディの形式を定義するための基底クラスをインポートしている。ChatRequestやInputsクラスを作るときに継承する→。「questionはstring型」などの型チェックを自動でやってくれる。 型が違うデータが来たときにエラーを返す。
from fastapi import APIRouter #APIのルーティングを管理するクラスをインポートしている。APIRouter()でルーターを作成する。@router.post("/api/chat")でURLと関数を紐づける。main.pyでapp.include_router(chat.router)で組み込む。FastAPIが自動でJSONをChatRequestオブジェクトに変換。
from services import llm, rag, embedding #自作のservicesフォルダから各モジュールをインポートする。
from fastapi import Request #ブラウザからのリクエスト情報を入れるオブジェクトをインポートする。slowapiがIPアドレスを取得するために使う。chat関数の第1引数に指定することでslowapiが自動でIPアドレスを取り出してカウントする
from limiter import limiter #limit.pyで作成したLimiterのインスタンス。元はslowapi。@limiter.limit("20/minute")でレート制限を適用する。main.pyで作ったlimiterをchat.pyで使えるようにする
class Inputs(BaseModel):
    question: str
    conversation_history: str = ""
class ChatRequest(BaseModel):
    inputs: Inputs
router = APIRouter()

@router.post("/api/chat") #「@」はデコレーターといい、関数の前に配置して、関数の実行前に追加の処理を行う仕組み。ここでは「このURLにPOSTリクエストが来たらこの関数を実行する」という処理。
@limiter.limit("20/minute") #1分間に処理するチャットは20までとここで決める。
async def chat(request: Request,body: ChatRequest): #chat関数を作成する。引数にはFastAPIライブラリからインポートしたRequest（ブラウザからのリクエスト情報を入れるオブジェクト）とpydantic（データの型チェックを行う）からインポートしたべーずとなる型から作成したChatRequestを取る。
    #以下、入力バリデーションをチェックする。
    #①空白のみチェック
    question = body.inputs.question #バリデーション用の変数questionを作成する。bodyの実態は引数にあるChatRequest、これは9行目でinputという項目を持っている。このinputは6行目でInputsという項目を持っている。page.tsxの35行目でユーザーの入力した値が入る変数として定義されている。
    if not question.strip(): #strip()はPython標準の関数で、文字列の残後から空文字を削除することができる。※Pythonでは空文字はFalse、文字がある場合はTrueとして扱われます。
        return {"outputs" : None, "error" : "質問を入力してください"}
    #②最大文字数チェック
    if len(question) > 500:
        return {"outputs" : None, "error" : "質問は500文字以内で入力してください。"}
    #③危険な文字列の除去
    question = question.replace("<","&lt;").replace(">","&gt;")
    #以下、引数を用いてRAG検索を行う処理
    try:
        # 1. 質問文をベクトル化する
        question_vector = embedding.get_embedding(question)
        # 2. Supabaseで類似検索する
        search_results = rag.search_documents(question_vector)
        # 3. Geminiで回答を生成する
        answer = llm.generate_answer(search_results,question)
        # 4. 結果を返す
        return {
            "outputs": answer,
            "error": None
            }
    except Exception as e:
        return {
            "outputs": None,
            "error": str(e)
        }
    