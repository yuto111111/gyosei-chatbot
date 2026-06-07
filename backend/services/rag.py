import os # OSの環境変数を呼び出すためのモジュールを呼びだす。（python標準のモジュール）
from dotenv import load_dotenv # .envファイルを読み込むためのモジュールを呼びだす。
import fitz
from supabase import create_client # Supabaseのクライアントを作成するためのモジュールを呼びだす。
load_dotenv() # .envファイルを読み込む
SUPABASE_URL = os.getenv("SUPABASE_URL") # .envファイルに記載されているSupabaseのURLをOSの環境変数として格納する。
SUPABASE_KEY = os.getenv("SUPABASE_KEY") # .envファイルに記載されているSupabaseのAPIキーをOSの環境変数として格納する。
supabase = create_client(SUPABASE_URL, SUPABASE_KEY) # Supabaseのクライアントを作成する。

def extract_text(pdf_data): # 引数で渡されたPDFのバイト列からテキストを抽出する関数。引数のpdf_dataは、def get_pdf(file_name):から取得したPDFのバイト列。（引数名は事由に決めてよい）
    doc = fitz.open(stream=pdf_data, filetype="pdf") # fitzを使って、引数で渡されたPDFのバイト列からテキストを抽出するためのドキュメントオブジェクトを作成する。引数のstreamは、PDFのバイト列を指定する。filetypeは、ファイルの種類を指定する。
    result = "" # 抽出したテキストを格納するための空の文字列を用意する。
    for page in doc: # PDFの各ページをループ処理する。docは、PDFのドキュメントオブジェクトで、for page in docで、PDFの各ページを順番に処理することができます。
        result += page.get_text() # PDFの各ページからテキストを抽出して、resultに追加する。page.get_text()は、ページからテキストを抽出するための関数。
    result = result.replace("\x00", "")  # ヌル文字を除去する
    return result # PDFから抽出したテキストを返す。

def split_text(result): # PDFから抽出したテキストを分割する関数。
    chunks = [] # 分割したテキストを格納するための空のリストを用意する。
    for i in range(0, len(result), 500): # PDFから抽出したテキストを500文字ごとに分割するためのループ処理。range関数は、0からlen(result)までの範囲（lenでテキストの長さを示す）で、500ずつ増加する数列を生成する。
        chunks.append(result[i:i+500]) # 分割したテキストをchunksリストに追加する。result[i:i+500]は、resultのi番目からi+500番目までの文字列を取得するスライス表記。
    return chunks # 分割したテキストのリストを返す。

def save_pdf_record(file_name): # PDFの取り込み履歴をSupabaseに保存する関数。
    result = supabase.table("pdf_files").insert({"file_name": file_name}).execute()  # Supabaseのテーブル「pdf_files」に、引数で渡されたファイル名を保存する。insert関数は、テーブルに新しいレコードを追加するための関数。引数は、追加するレコードのデータを辞書形式で指定する。execute関数は、クエリを実行するための関数。
    return result.data[0]["id"]  # 作成したレコードのIDを返す。result.dataは、クエリの実行結果を格納する属性。result.data[0]は、クエリの実行結果の最初のレコードを取得する。["id"]は、そのレコードのIDフィールドの値を取得する。
# supabase.table(テーブル名).insert({"テーブル名": 引数}).execute()でinsertクエリとなる。 
#・変数名は自由に決められる（resultでなくrtなどでも問題ない）
#・.dataはSupabaseのオブジェクトが持つ属性（spabaseはdataという属性の中にidやファイル名などカラムを保持して返してくる。）
#・execute()でDB登録が実行される
#・Supabaseは常にリスト形式で返す
#・data[0]で最初のレコードを取得する（複数レコードをinsertした場合にはdata[1]で２つ目のinsertしたデータ、data[2]で3つ目のinsertしたデータを取得する）

# 今回はファイル名しか指定してinsertしていないが、それはIDに関しては自動裁判するようにspabase側で設定しており、
# chunk_countdefault 0 で自動的に0が入るため。全チャンク保存完了後にupdateで更新する
# statusdefault 'processing' で自動的にprocessingが入る
# error_messagenull許容のため空でよい。エラー発生時だけupdateで更新する
# created_atdefault now() で自動的に現在時刻が入るため、空でよい。

def save_document(chunk,embedding,file_name,chunk_index,pdf_file_id): # PDFのデータをdocumentテーブルに保存するための関数。
    supabase.table('documents').insert(
        {'content': chunk,
         'file_name': file_name,
         'embedding': embedding,
         'chunk_index' : chunk_index,
         'pdf_file_id' : pdf_file_id
         }
        ).execute() # Supabaseのテーブル「documents」に、引数で渡されたファイル名を保存する。insert関数は、テーブルに新しいレコードを追加するための関数。引数は、追加するレコードのデータを辞書形式で指定する。execute関数は、クエリを実行するための関数。

def update_pdf_record(pdf_file_id,chunk_count): # PDFの取り込み履歴をSupabaseに保存する関数。引数のpdf_file_idは、def save_pdf_record(file_name):から取得したPDFファイルのID。
    supabase.table("pdf_files").update({"status": "completed","chunk_count": chunk_count}).eq("id", pdf_file_id).execute() # PDFの取り込み履歴をSupabaseに保存する関数。Supabaseのテーブル「pdf_files」のレコードのstatusをprocessingからcompletedに更新する。update関数は、テーブルのレコードを更新するための関数。引数は、更新するレコードのデータを辞書形式で指定する。eq関数は、更新するレコードを特定するための関数。引数は、特定するカラム名と値を指定する。execute関数は、クエリを実行するための関数。

def search_documents(vector,match_count=5): # ベクトル化されたクエリをもとに、類似したドキュメントをSupabaseから検索する関数。引数のquery_vectorは、ベクトル化されたクエリ。match_countは、検索するドキュメントの数。
    result = supabase.rpc("match_documents", { # SupabaseのRPC（Remote Procedure Call）機能を使って、ベクトル化されたクエリをもとに、類似したドキュメントをSupabaseから検索する。rpc関数は、RPCを呼び出すための関数。引数は、呼び出すRPCの名前と、RPCに渡す引数を辞書形式で指定する。
        "query_embedding": vector,
        "match_count": match_count
    }).execute() # クエリを実行するための関数。
    return result.data # 検索結果を返す。result.dataは、クエリの実行結果を格納する属性。
   