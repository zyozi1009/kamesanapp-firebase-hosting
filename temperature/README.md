# 祝日アラームの気温平均

[気象庁の天気分布予報](https://www.jma.go.jp/bosai/wdist/) の気温を祝日アラーム用に抽出・加工。観測値ではありません。利用条件は[気象庁ホームページ](https://www.jma.go.jp/jma/kishou/info/coment.html)を参照してください。

日本時間の0、6、12、18時台に取得。各発表から24時間以内の予報のうち各対象時刻に最初に保存した値を採用。集計対象は前日まで14日、同時刻が7日分以上ある場合のみ合計/件数で平均を配信。欠測は - 。ユーザーや端末のデータは収集しません。

temperature-v1 ブランチで集計し、平均ファイルだけを https://kamesanapp.web.app/holiday-alarm/temperature/v1/ で配信。history は対象日時別の集計用入力で直近14日と当日以降の予報を保持。過去のGitコミットは残ります。gzip 展開後の先頭64文字は地点リストのハッシュ、以降は各地点の気温+90を1バイトで格納。配信TSVは先頭行にJMA1、基準日、ファイル番号。各行は地点番号と0時から3時間刻みの8枠です。再実行は Actions → Holiday feeds → Run workflow で temperature をオン。公開時のみ check_only をオフ。
