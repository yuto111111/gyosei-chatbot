#フロントエンドは2段階のビルドになっています。① builderステージ　← ビルドする（重い作業）② runnerステージ　← ビルド済みファイルだけ使って起動（軽い）

#Docker上何も入っていない（binやusr、etcなどLinux標準ライブラリのフォルダだけある状態）ファイルにNodeをインストールする。builderという名前で。
FROM node:20-slim AS builder

#Dockerファイルにappフォルダを作成する
WORKDIR /app

#ライブラリをインストールする。COPY コピー元1 コピー元2 コピー元3 ... コピー先という書き方。（最後がコピー先）
#今回コピー先に指定している「./」は、Dockerフォルダの「app」フォルダを指定している。
#package.jsonは値が変わることがある。 package-lock.jsonは固定値。
#npmは、Node.jsのパッケージ管理ツール（PythonでいうpipP）。ciはclean installの略。コピーしたライブラリをもとに、webからライブラリをインストールするということ。
COPY package.json package-lock.json ./
RUN npm ci

#COPY コピー元　コピー先。つまり、フロントエンドのソースをすべてDockerのappフォルダにコピーしてくるということ
COPY . .
#このファイルをビルド。つまり、コードをブラウザが高速に読み込める形式に変換する作業です。Typescriptはブラウザが読めないのでjavaScriptに変えたり、コメントを消したりします。
RUN npm run build


# 実行ステージ（ビルド済みファイルだけ使って起動する軽い箱）
FROM node:20-slim AS runner

# Dockerファイルにappフォルダを作成する。runnerという名前で。
WORKDIR /app

# builderステージでビルドしたファイルだけをrunnerにコピーする
# ソースコードやnode_modulesは含めない（箱を軽くするため）
#以下の３つは、ビルドしたときにもともとのファイルが自動で組み替えられて作成されている。
#standalone/　← server.jsが入っている（サーバー起動に必要）
#static/　　　← CSS・JS・画像などの静的ファイル
#cache/　　　← キャッシュ（不要）
#COPY コピー元　コピー先。つまり、ビルドしたソースをすべてDockerのappフォルダ（「./」は現在のフォルダ）にコピーしてくるということ
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
COPY --from=builder /app/public ./public

# Cloud Runは8080番ポートを使う決まり
EXPOSE 8080

# 環境変数でポートを8080に指定する
ENV PORT=8080

# 箱を起動したときにserver.jsで起動する
CMD ["node", "server.js"]
