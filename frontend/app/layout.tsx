import type {Metadata} from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "行政手続きAIアシスタント",
  description: "行政手続きに関する質問にAIが回答します"
}

export default function RootLayout
({children}:  /*Next.jsはフォルダ構造を見て自動的に page.tsx を children として渡してくれます。*/
{children : React.ReactNode}){
  return(
    <html lang = "ja">
      <body>
        <header className = "bg-blue-900 text-white p-4">
          <h1 className="text-xl font-bold">行政手続きAIアシスタント</h1>
        </header>
        <main>{children}</main>
        <footer className = "bg-gray-100  text-gray-600 p-4">
          <p className = "text-sm text-center">
            免責事項
          </p>
            <p className = "text-sm">
            このAIアシスタントは、行政手続きに関する一般的な情報を提供することを目的としていますが、提供される情報は完全で正確であるとは限りません。ユーザーは、提供された情報を参考にする際には、必ず公式の行政機関のウェブサイトや担当部署に確認することをお勧めします。当AIアシスタントは、提供された情報に基づいて行動した結果について、一切の責任を負いません。
            </p>
        </footer>
      </body>
    </html>
  )
}