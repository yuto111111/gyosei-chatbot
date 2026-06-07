from slowapi import Limiter #slowapiライブラリからLimiter（レート制限を行う）
from slowapi.util import get_remote_address #slowapiから、クライアント側から送られてくるJsonを見てそのIPを取得するライブラリを取得。

limiter = Limiter(key_func=get_remote_address) #インスタンスを作成し、そこにIPを取得するようにさせる。