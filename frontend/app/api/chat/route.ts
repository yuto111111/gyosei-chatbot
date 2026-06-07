/*本ファイルはAPI_KEYを扱うためのファイル。page.tsxなどは"use client"を指定しているせいでブラウザでソースを確認できる。
その場合、API_KEYがブラウザのソースコードに表示されてしまうため、バックエンド側でAPI_KEYを管理する必要がある。*/

import {NextRequest,NextResponse} from "next/server" /*next/serverライブラリから2つの型をインポート、{}がついているのは、ライブラリ側で名勝指定があるものはこう書かなければならないから。
                                                    インポートしている型は、このファイルの処理で必要なjson()メソッドを持っているheaders()メソッドやurl・methodなどの情報を持っている。
                                                    例えばstringだと→ ただの文字列型→ json()メソッドを持っていないなど、この後の処理が動かなくなる。*/

/*以下、POSTメソッドが呼び出された際に動く関数。なぜブラウザでPOSTメソッドが呼び出された際にこの関数が呼び出されるかというと、
関数名がHTTPメソッド名と一致していれば自動で紐づくのがNext.jsのAPI Routesの仕組みがあるから。
asyncは非同期処理であることを明示している。この処理の完了を待たずに別の処理を同時に実施できる。*/
export async function POST(request : NextRequest){
    const body = await request.json() /*リクエストボディをインスタンス化する。つまりJSONで送られてきたものをJavaScript形式に変換している。*/
    const apiKey = process.env.API_KEY /*環境変数のAPIKEYをインスタンス化する。ここで使用しているprocessとは、tsのosと思えばいい。Node.js（サーバー側JavaScript）が標準で持っているオブジェクト。標準搭載しているのでインポート不要。実際に見ているのはCloud RunのUI画面で設定した環境変数、またはローカルのfrontend/.env.local*/
    const backendUrl = process.env.BACKEND_URL ?? "http://localhost:8000" /*環境変数のBACKEND_URLをインスタンス化する。Cloud RunのUI画面で設定した環境変数、またはローカルのfrontend/.env.local。もし環境変数が設定されていない場合は、ローカルのバックエンドURLを使用する。*/
    /*以下の変数にAPIKEYをヘッダーを付与する。これがバックエンドに送られる。
    fetchは指定のURLにHTTPリクエストを送り、結果を送る関数。JavaScript標準搭載
    fetch(URL, オプション)という書き方をする。オプションは通常{}という辞書型で記載するのが普通。
    apiKey ??"" これは、apiKeyを代入し、もしapiKeyがundefinedの場合は空文字を使うという記載。
    "Content-Type": "application/json"がないとFastAPIがデータの形式を判断できない。
    body:JSON.stringify(body)ではJavaScript形式になっていた内容をJSONに変更している。*/
    const response = await fetch(
        `${backendUrl}/api/chat`,
        {
            method:"POST",
            headers:{
                "Content-Type": "application/json",
                "x-api-key":apiKey ??""
            },
            body:JSON.stringify(body)
        }
    )

    const data = await response.json() /*レスポンスをJSON形式で解析。awaitは通信が完了するまで待つということ。response.json()はレスポンスの内容をJSON形式で解析する関数。*/
    return NextResponse.json(data) /*NextResponse.json()は、JavaScriptオブジェクトをJSON形式のHTTPレスポンスに変換する関数。dataはバックエンドからの応答をJavaScriptオブジェクトとして保持している。これをクライアントに返す。*/
}