import os # OSの環境変数を呼び出すためのモジュールを呼びだす。（python標準のモジュール）　osはOS自体が持っている機能をPythonから使うためのライブラリ。
from dotenv import load_dotenv # .envファイルを読み込むためのモジュールを呼びだす。
from google.cloud import storage # venv/Libの中にインストールしたGooglecloudのstorage機能を呼び出す。
load_dotenv() # .envファイルを読み込む
BUCKET = os.getenv("BUCKET_NAME") # .envファイルに記載されているGooglestorageの環境変数をOSの環境変数として格納する。


def get_pdf(file_name):
    storage_client = storage.Client() # １行目でimportしたGoogle Cloud Strorageのクライアント（実態）を生成。
    bucket = storage_client.bucket(BUCKET) # Google Cloud Storageのバケット（箱）を指定。
    blob = bucket.blob(file_name) # 指定したバケットの中から、引数で指定したファイル名のblob（Binary Large Object の略で「大きなバイナリデータの塊」）を指定する（この段階ではまだデータはDLしていない）。
    data = blob.download_as_bytes() # blobをバイト列としてダウンロードする。    
    return data #　Cloud StorageからPDFを取得した値を返す。
