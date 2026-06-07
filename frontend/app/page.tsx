"use client" /*Next.jsの特定のファイルがクライアントサイドで実行されることを示すディレクティブ。これにより、ReactのフックやブラウザAPIを使用できるようになる。*/
import {useState} from "react"
import ReactMarkdown from "react-markdown"

export default function Home() {
  const [messages, setMessages] = useState<{ role: string; content: string }[]>([]) /*会話履歴を保持。配列を指定。*/
  const [input, setInput] = useState("") /*ユーザーの入力を保持。初期値は空文字。*/
  const [isLoading, setIsLoading] = useState(false) /*AIの応答を待っているかどうかを保持。初期値はfalse。*/

  const handleReset = () =>{
    setMessages([])/*会話履歴を空にする*/
    setInput("")/*入力欄を空にする*/
  }

  const handleCopy = (content:string) =>{ /*引数に文字列を取る関数。AIの回答テキストをクリップボードにコピーできるようにする関数*/
    navigator.clipboard.writeText(content)
  }

  const handleSubmit = async () => {
    if (input.trim() === "") 
      return /*入力が空の場合は何もしない。*/

    const userMessage = { role: "user", content: input } /*ユーザーのメッセージをオブジェクトとして作成。roleは"user"、contentはユーザーの入力。*/
    setMessages([...messages, userMessage]) /*会話履歴にユーザーメッセージを追加。スプレッド構文で既存のメッセージを展開し、新しいメッセージを追加。*/

    setIsLoading(true) /*AIの応答を待っている状態にする。*/

    setInput("") /*質問欄をクリアする*/

    try {
      const response = await fetch( /*awaitは通信が完了するまで待つということ。const response = await fetch(URL, オプション)の書き方。fetchは指定したURLにHTTPリクエストを送って結果を受け取ります。*/
        "/api/chat",/*フロントエンドのルーターを呼ぶ*/
        { /*オプション部分が{}なのは、キーと値を保持する辞書型で渡したいため*/ 
          method: "POST", /*HTTPメソッドはPOST。データを送信するため。*/
          headers: { "Content-Type": "application/json" }, /*リクエストヘッダー。Content-Typeは送信するデータの形式を指定。ここではJSON形式で送ることを示す。「application/json」はHTTP規格においてのJSONの正式名称（HTTPの規格）*/
          body: JSON.stringify({ inputs: { question: input, conversation_history: "" } }) /*リクエストボディ。会話履歴とユーザーメッセージをJSON形式で送る。スプレッド構文で既存のメッセージと新しいユーザーメッセージをまとめて送る。「JSON.stringify」はJavascript（typescript）に標準搭載されている関数で、オブジェクトをJSON文字列に変換する。*/
        }
      ) 
      const data = await response.json() /*レスポンスをJSON形式で解析。awaitは通信が完了するまで待つということ。response.json()はレスポンスの内容をJSON形式で解析する関数。*/
      if (data.error){ /*もしerrorがNoneでないのであれば*/
        const ErrorMessage = {role:"ai",content:data.error} /*エラーメッセージを入れる変数を作成。SetMessages関数をこの後呼び出し、messagesにセットする。*/
        setMessages(prev =>[...prev,ErrorMessage]) /*messagesの配列に履歴すべてと、エラーメッセージを追加する。prevは現在の値を見る関数で、今回なぜmessagesを見に行けるかというと、6行目で、SetMessagesに使用する関数はmessagesであることを定義しているから。*/
        setIsLoading(false)
        return
      }
      const aiMessage = { role: "ai", content: data.outputs} /*AIの応答をオブジェクトとして作成。roleは"ai"、contentはバックエンドからの応答（data.outputs）。*/
      setMessages(prev =>[...prev, aiMessage]) /*会話履歴とAIの応答を追加。（userMessageは24行目で追加済み）スプレッド構文で既存のメッセージを展開し、新しいAIの応答を追加。prevは最新の値を見る、ここでは6行目で定義されているmessages。prev =>としているのは、prevを使う際は関数として渡す必要があるから。*/
      setInput("") /*入力フィールドを空にする。ユーザーが次の質問を入力できるようにするため。*/
      setIsLoading(false) /*AIの応答を待っている状態を解除。*/
    }
    catch (error){
      setIsLoading(false) /*エラーが発生した場合も、AIの応答を待っている状態を解除。*/
    }
  }
  return (
    <div className = "flex flex-col flex-1 p-4"> 
    {/*チャット画面全体のスタイル。flexはフレックスボックスレイアウトを使用することを指定。flex-colは子要素を縦に並べることを指定。flex-1は利用可能なスペースを全て使うことを指定。p-4はパディングを4単位（Tailwind CSSのクラス）にすることを指定。*/}
      <div className = "flex gap-2 mb-4 flex-wrap"> {/*チャットの入力エリアのスタイル。flexはフレックスボックスレイアウトを使用することを指定。gap-2は子要素間のスペースを2単位にすることを指定。mb-4は下マージンを4単位にすることを指定。flex-wrapは子要素がコンテナの幅を超える場合に折り返すことを指定。*/}
        <button className = "bg-gray-100 text-gray-700 text-sm px-4 py-2 rounded-full border border-gray-300 hover:bg-gray-200" 
        onClick = {() => setInput("転入届の手続きは？")}>  {/*要素はスペースで区切る。ボタンがクリックされたときに入力フィールドを空にする。setInput()は入力フィールドの状態を更新する関数。*/}
          転入届の手続きは？
        </button>
        <button className = "bg-gray-100 text-gray-700 text-sm px-4 py-2 rounded-full border border-gray-300 hover:bg-gray-200" 
        onClick = {() => setInput("国保の脱退方法は？")}>
          国保の脱退方法は？
        </button>
        <button className = "bg-gray-100 text-gray-700 text-sm px-4 py-2 rounded-full border border-gray-300 hover:bg-gray-200" 
        onClick = {() => setInput("マイナンバーカードの申請方法は？")}>
          マイナンバーカードの申請方法は？ 
        </button>
      </div>
      <div className = "flex-1 overflow-y-auto mb-4 flex flex-col gap-3">
        {messages.map((message,index) => (/*「messagesの中から1件取り出して、messageという名前をつけて、アロー関数に渡してください」というもの。
                                        具体的には、messagesというリストをmapという関数を使い、messageという変数に１つずつ入れる（indexつまりその１つずつにキーを与えることも行う）、そしてそのmessage変数を使い、
                                        これが１回終わったら
                                        ＝＞の後に
                                        アロー関数でJSXに変換する 変換結果を新しいリストとして返す そのリストが画面に表示されるの処理を行う。
                                        これが１回終わったら、messagesのリストが空になるまでmessage変数に入れてfor文みたいなものを回すmessageはmessagesから１つずつ取り出した値を入れる変数名、ここで作成*/
          <div key = {index}
            className = {message.role === "user" ? "flex justify-end" : "flex justify-start"}>
              {/*外側のdiv。message.roleが"user"なら右寄せ（justify-end）、"ai"なら左寄せ（justify-start）にする。三項演算子で条件分岐。*/}
            <div className = {message.role === "user" ? "bg-blue-900 text-white px-4 py-3 rounded-2xl rounded-tr-sm max-w-[80%] text-sm" : "bg-gray-100 text-gray-800 px-4 py-3 rounded-2xl rounded-tl-sm max-w-[80%] text-sm"}>
              {/*内側のdiv。吹き出しの見た目を決める。message.roleが"user"なら青背景（bg-blue-900）、"ai"ならグレー背景（bg-gray-100）にする。*/}
              {message.role === "ai" ? (
                /*ReactMarkdownのライブラリを使ってMarkdown形式で表示させる*/
                <div className = "prose prose-sm max-w-none">
                  <ReactMarkdown>{message.content}</ReactMarkdown> 
                </div>
              ) :(
              message.content
              )}
              {/*messageのcontentキーの値を表示する。{}で囲むことでJavaScriptの変数として認識される。*/}
              {message.role === "ai" && (
                <div className = "flex justify-end mt-2">
                  <button
                    onClick = {() => handleCopy(message.content)}
                    className = "text-xs text-gray-400 hover:text-gray-600 border border-gray-300 rounded px-2 py-1">
                    コピー
                  </button>
                </div>
              )
              }
            </div>
          </div>
                                      )
        )}
        {/*以下は、isLoadingがtrueのときだけ表示する。&&演算子で条件分岐。送信中に「回答を生成中...」を表示するため。*/}
        {isLoading && (
          <div className ="flex justify-start">
            {/*ローディング表示の外側のdiv。左寄せにする。*/}
            <div className = "bg-gray-100 rounded-2xl px-4 py-2">
              {/*ローディング表示の内側のdiv。グレーの吹き出し形式で表示する。*/}
              回答を生成中...
            </div>
          </div>
        )
        }
      </div>
      {/*以下はやり直しボタン*/}
      {messages.length > 0 &&(
          <div className = "flex justify-end mb-2">
            <button
              onClick = {handleReset}
              className = "text-xs text-gray-500 hover:text-gray-700 border border-gray-300 rounded px-3 py-1">
                最初からやりなおす
            </button>
          </div>)}

      <div className = "flex gap-2"> 
        {/*以下、inputがテキスト入力ボックスであることを指定する
        type="text"はテキスト入力を指定。
        value={input}はuseStateのinput変数と連動。inputの値をテキストボックスに表示する。初期値は６行目の空文字。
        onChange はキー入力のたびにsetInputを呼んでinputを更新する。テキストボックスの値が変わったときに実行するイベント。eという名前は慣習（eventの略）。e.target.valueはイベントが発生した要素であり、今回はinputタグ（今回はこの<input/>そのもの）のこと。inputの状態をテキストボックスの値で更新する。
        onClickはEnterキーが押されたときだけhandleSubmitを実行する。
        placeholderは未入力時に表示されるテキスト。*/}
        <input 
        type = 'text'
        value = {input}
        onChange = {(e)=> setInput(e.target.value)}
        onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
        placeholder = "質問を入力してください"
        className = "flex-1 border border-gray-300 rounded-lg px-4 py-2"
        />
        {/*以下、送信ボタン。
        onClick={handleSubmit}はボタンがクリックされたときにhandleSubmit関数を実行する。
        disabled={isLoading}はisLoadingがtrueのときボタンを押せなくする（二重送信防止）。
        bg-blue-900はボタンの背景色を濃い青にする。
        text-whiteはボタンの文字色を白にする。
        px-4 py-2は左右・上下の余白。
        rounded-lgは角を少し丸くする。
        */}
        <button
          onClick={handleSubmit}
          disabled={isLoading}
          className="bg-blue-900 text-white px-4 py-2 rounded-lg">
          送信
        </button>
      </div>
    </div>
  )
}