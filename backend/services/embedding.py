import os # OSの環境変数を呼び出すためのモジュールを呼びだす。（python標準のモジュール）
from dotenv import load_dotenv # .envファイルを読み込むためのモジュールを呼びだす。
import vertexai # Vertex AIの機能を呼び出すためのモジュールを呼びだす。
from vertexai.language_models import TextEmbeddingModel # Vertex AIのテキスト埋め込みモデルを呼び出すためのモジュールを呼びだす。
load_dotenv() # .envファイルを読み込む
GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID") # .envファイルに記載されているGCPのプロジェクトIDをOSの環境変数として格納する。

def get_embedding(text): # 引数で渡されたテキストをベクトル化する関数。引数のtextは、def split_text(result):から取得したテキストのチャンク。
    vertexai.init(project=GCP_PROJECT_ID, location="asia-northeast1") # Vertex AIを初期化する。引数のprojectは、GCPのプロジェクトIDを指定する。locationは、Vertex AIのリージョンを指定する。
    embedding_model = TextEmbeddingModel.from_pretrained("text-multilingual-embedding-002") # Vertex AIのテキスト埋め込みモデルを呼び出す。引数は、使用するモデルの名前を指定する。
    embeddings = embedding_model.get_embeddings([text]) # 引数で渡されたテキストをベクトル化する。# [text] → 1つのテキストをリストで渡している
    return list(embeddings[0].values) # ベクトル化されたテキストを返す。embeddings[0]は、ベクトル化されたテキストの最初の要素を取得する。valuesは、ベクトルの数値を取得するための属性。list()でリスト形式に変換して返す。
