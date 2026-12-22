# 公開台本（GitHub Pages）
- 正本は episodes/<slug>/script.md。コピー台本を管理しない。
- ページは site/transcripts/<slug>/index.html。放送局詳細から「台本を読む」。台詞は ## 本編 の Host/Guest/Host + Guest と CAST の実名解決、JSON subtitle のみ。読み上げ speech、フロントマター、内部命令、その他セクションは非表示。未知形式は拒否。
- 既定は非公開。site/tools/transcript-publications.json には公開済み動画ID、canonical raw SHA256、確認日・証拠を記録。制作記録から承認する場合 renderScriptSha256 も記録（改行末尾以外一致、公開動画のSHAとの一致必須）。音声と直接比較していない回はその旨明記する。
- publication.json の actualPrivacy=public、未来ではない公開日時、索引の厳密な oEmbed 到達、YouTube Data API videos.list の privacyStatus=public、channelId=UCqypotA8XntTTIKTzp6DJfw のすべてが成立する場合だけ生成する。oEmbedだけでは限定公開を区別できない。ネット失敗や未設定secretは非掲載。既存索引の従来掲載ポリシーは維持。
- GitHub Actionsに YT_PUBLIC_STATUS_API_KEY を公式YouTube Data APIで有効な秘密として（管理者が）登録する必要がある。値はリポジトリ・ログ・PRに書かない。未設定では実物は生成されない。日次監査で公開解除・ハッシュ変化・確認不能のページとリンクを削除する。静的ホスティングは実時間のアクセス制御ではないため、公開解除時には公開記録更新と workflow_dispatch を即時行う。最大日次チェックの時間差やキャッシュ、Gitの過去コミットは残りうるので、機密データをそもそも公開しない。
- Studioで公開確認済みかつ制作証跡が一致した#52を初回候補としてmanifestに登録。他回は同様に検証してから追加する。#56/#57は投稿は公開済みだが正規publication receiptが未確認のため保留。未公開#58以降も除外。
- テスト: python3 -m unittest discover -s site/tools -p 'test_transcripts.py' -v
- 短期のStudio公開証明だけで自動掲載する方法は限定公開への変更を最大24時間見逃すため採用せず、公式API照会が失敗したら閉じる。
