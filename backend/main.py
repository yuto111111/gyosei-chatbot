from fastapi import FastAPI #FastAPIをインポート。FastAPIは、PythonでAPIサーバーを構築するためのフレームワークです。
from fastapi.middleware.cors import CORSMiddleware #FastAPIライブラリのCORS設定機能の設定を行うクラスを呼び出す。CORSとはどのオリジンからのアクセスを許可するか設定する機能。
from slowapi import _rate_limit_exceeded_handler # _rate_limit_exceeded_handler：制限を超えたときに429エラーを返す関数。先頭の_はライブラリ内部用の関数という意味の慣習。
from slowapi.errors import RateLimitExceeded #レート制限を超えたときに発生するエラーの種類
from limiter import limiter #レート制限の処理を行う関数をインポート。
from routers import ingest, chat #ingest.pyとchat.pyのAPIRouterを呼び出すために、routersパッケージからそれぞれのモジュールをインポート
from fastapi import Depends,HTTPException,Header
#Depends：「このAPIを呼び出す前に必ずこの関数を実行してください」と指定するもの。今回はrouter設定部分で使用している。
#HTTPException：HTTPエラーを返すためのクラス。今回はAPIKeyが間違っていた時に401（サーバーの認証エラー）を返す。
#Header：リクエストのヘッダーから値を取り出すためのクラス。今回はリクエストのヘッダーからx_api_keyという値を取り出すために使用。
from dotenv import load_dotenv #環境変数を読み込むための関数をインポート。環境変数とは、APIキーなどの機密情報をコードに直接書かずに、外部ファイル（.env）に保存して管理する方法。
import os #環境変数からAPIKeyを取り出し、フロントから送られてきたヘッダーと照合するために使用。
load_dotenv() #環境変数を読み込むための関数。引数は、.envファイルの中で読み込みたい環境変数のキーを指定する。今回は引数を指定していないので、.envファイルの中の全ての環境変数を読み込む。

#API認証機能
def verify_api_key(x_api_key:str = Header(...)): #引数の中で、フロントエンドから送られてきたリクエストのHeaderの中からx_api_keyというキーの値を取り出している。(...)は必須という意味。ヘッダーにx-api-keyがない場合はエラーを返す。
    api_key = os.getenv("API_KEY")
    if x_api_key != api_key:
        raise HTTPException(status_code=401,detail="Invalid API Key") #raiseは例外を発生させる→ 処理を強制的に中断する→ 以降の処理は一切実行されない。status_codeやdetailという変数名はHTTPExceptionライブラリで決まっている変数名。

app=FastAPI() #FastAPIのインスタンスを作成。これが、APIサーバーの本体となります。
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler) #add_exception_handle(a,b)で、aという型のエラーが発生した際にbという処理を行う。この関数はFastAPIのライブラリ。引数もそれぞれslowapiが提供するエラークラスと関数。

app.add_middleware( # FastAPIアプリケーションにミドルウェアを追加する。ミドルウェアはリクエストとレスポンスの間に入って処理をする仕組み。つまり、異なるオリジン間の通信を制御する仕組み。
    CORSMiddleware, # CORSの設定を行うミドルウェア。異なるオリジン間の通信を制御する。
    allow_origins=["http://localhost:3000",
                   "https://frontend-996791720295.asia-northeast1.run.app"], # アクセスを許可するオリジンのリスト。フロントエンドのURL（localhostとデプロイ後の画面）からのアクセスを許可する。
    allow_credentials=True, # クッキーや認証情報を含むリクエストを許可する。
    allow_methods=["*"], # 許可するHTTPメソッド。*はGET・POST・PUT・DELETEなど全てのメソッドを許可する。
    allow_headers=["*"], # 許可するリクエストヘッダー。*はContent-Typeなど全てのヘッダーを許可する。
)

#以下、ルーターの設定を行う。引数で各ファイルのルーターを取り込んでいる。また、依存性を注入し、このルーターが呼び出された際に、その中の関数を実行する前にAPIKeyチェックを実施する。
app.include_router(ingest.router,dependencies = [Depends(verify_api_key)]) #APIRouterをFastAPIアプリケーションに組み込むための関数を呼び出す。引数は、ingest.pyで定義したAPIRouterのインスタンスとDepends。今回はapiチェックの関数のみだが、Dependsでは複数のチェック関数を引数としてとるため、[]で引数を指定している。
app.include_router(chat.router,dependencies = [Depends(verify_api_key)]) #APIRouterをFastAPIアプリケーションに組み込むための関数を呼び出す。引数は、ingest.pyで定義したAPIRouterのインスタンスとDepends。今回はapiチェックの関数のみだが、Dependsでは複数のチェック関数を引数としてとるため、[]で引数を指定している。

@app.get("/") #ルートエンドポイントを定義するためのデコレーター。APIのルートURL（例：http://localhost:8000/）にアクセスしたときに、この関数が実行されるようになります。
def read_root():
    return {"toppage":"サーバーが動いています"}

@app.get("/api/health") #ヘルスチェック用のエンドポイントを定義するためのデコレーター。APIのURL（例：http://localhost:8000/api/health）にアクセスしたときに、この関数が実行されるようになります。
def health_check():
    return{"status":"ok"}