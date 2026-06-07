from pydantic import BaseModel #BaseModelをインポート。BaseModel はリクエストのデータ形式を定義するための「設計図の土台」です。これを継承してクラスを作ることでJSONの自動変換・バリデーション機能が使えます。
from fastapi import APIRouter #APIRouterをインポート。「URLの受付窓口を作るための機能」です。main.py の FastAPI() と同じようにエンドポイントを定義できますが、機能ごとに分離して管理するために使います。
from services import storage, rag, embedding  # 各サービスを呼び出すため
class IngestRequest(BaseModel): #IngestRequestクラスを定義 (BaseModel) はBaseModelを継承するという意味です。 ingest関数に渡されるリクエストのデータ形式を定義するためのクラスです。APIリクエストのJSONボディにfile_nameというフィールドが必要で、その値は文字列であることを指定しています。
    file_name: str #file_nameフィールドを定義 　　例：{"file_name": 123} のように数値が来た場合、IngestRequestで検証→file_name: str なのに数値が来た → エラー　→FastAPIが自動でエラーレスポンスを返す
router = APIRouter() #APIRouterのインスタンスを作成。これ以降 @router.post() のようにエンドポイントを定義できます。

@router.post("/api/ingest")
def ingest(request: IngestRequest): #ingest関数を定義。
    try: #例外処理のtryブロックの開始。PDFの取り込み処理を実行するため。
        pdf_data = storage.get_pdf(request.file_name) #Cloud StorageからPDFを取得する関数を呼び出す。引数は、APIリクエストのJSONボディから取得したファイル名。
        text = rag.extract_text(pdf_data) #PDFからテキストを抽出する関数を呼び出す。引数は、Cloud Storageから取得したPDFのバイト列。
        chunks = rag.split_text(text) #PDFから抽出したテキストを分割する関数を呼び出す。引数は、PDFから抽出したテキスト。
        pdf_file_id = rag.save_pdf_record(request.file_name) #PDFの取り込み履歴をSupabaseに保存する関数を呼び出す。引数は、APIリクエストのJSONボディから取得したファイル名。返り値は、PDFファイルのID。
        for i,chunk in enumerate(chunks): #i は0からチャンク数-1までの番号です。chunkは分割されたテキストの各部分です。
            vector = embedding.get_embedding(chunk) #テキストをベクトル化する関数を呼び出す。引数は、分割されたテキストの各部分。
            rag.save_document(chunk,vector,request.file_name,i,pdf_file_id) #PDFのデータをdocumentテーブルに保存するための関数を呼び出す。引数は、分割されたテキストの各部分、テキストをベクトル化した値、APIリクエストのJSONボディから取得したファイル名、チャンクの番号、PDFファイルのID。
        rag.update_pdf_record(pdf_file_id,len(chunks)) #PDFの取り込み履歴をSupabaseに保存する関数を呼び出す。引数は、PDFファイルのID、分割されたテキストの数。
        return {
            "file_name": request.file_name,
            "status": "success",
            "chunks": len(chunks),
            "message": f"{len(chunks)} 件のチャンクを保存しました"
        } 
    except Exception as e: #例外処理のexceptブロックの開始。PDFの取り込み処理の中でエラーが発生した場合に、エラーメッセージを返すため。
        return{
            "file_name": request.file_name,
            "status": "error",
            "message": str(e)
        }