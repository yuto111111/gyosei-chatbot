#Docker上何も入っていない（binやusr、etcなどLinux標準ライブラリのフォルダだけある状態）ファイルにPythonをインストールする
FROM python:3.11-slim

#Dockerファイルにappフォルダを作成する
WORKDIR /app

#そこにrequirements.txtをインストールする。これには本アプリで使用しているライブラリ一覧が記載されている。
COPY requirements.txt .

#ライブラリをインストールする。この時に、キャッシュを作成しないという指示を追加しています。
RUN pip install --no-cache-dir -r  requirements.txt

#OPY コピー元　コピー先。つまり、appフォルダにこのバックエンドフォルダをコピーします。
COPY . .

#Cloud Runが使う8080番を開放
EXPOSE 8080

#起動コマンド（uvicorn）
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]