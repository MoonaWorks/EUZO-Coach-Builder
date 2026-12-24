# EUZO Coach Builder 0.1.0

[English README](README.md)

Windows 用のオフラインビルダーです。お持ちの Euro Truck Simulator 2 (ETS2) 1.62 と Coaches DLC から、右ハンドル・右側通行仕様の **EUZO AERO ACE** MOD を生成します。

EUZO AERO ACE は、ETS2 の MAN Coach をベースにした AERO ACE 風の非公式 MOD です。実車を完全には再現しておらず、内装は MAN Coach ベースです。SCS Software、MAN、実車メーカーによる公認・提携はありません。

## プロジェクトの目的と配布方針

本プロジェクトは完成済みMODの配布ではなく、利用者自身がMODを生成するための作成キットを提供するものです。Pythonによって利用者自身のゲームデータを抽出・加工し、AERO ACE風の外装へ変換します。純正SCS、抽出済み車両データ、生成済みMODは同梱していません。EUZOの名称は実在メーカーとの区別および権利関係への配慮によるものです。

個人利用および個人利用のための改変を許可します。キット、改変版、生成されたMODの再配布は禁止します。[利用条件・免責事項](LICENSE.ja.md)および[権利関係の通知](NOTICE.ja.md)を確認してください。

**サポートは一切行いません。対応はETS2 1.62のみで、他のバージョンへの対応予定はありません。**

制作名義：MoonaWorks

## 用意するもの

- Windows 64 ビット、Windows PowerShell、Yu Gothic UI フォント
- ETS2 1.62 と **Coaches DLC**。Steam で所有するゲームと DLC をインストールし、ゲームフォルダを指定します。必要なファイルは `base.scs`、`base_share.scs`、`base_vehicle.scs`、`def.scs`、`dlc_bus.scs` です。
- Blender **3.6.23**。同梱 Python 3.10 と NumPy 1.23.5 を使います。
- Windows x64 対応の **ConverterPIX** と **SCS Conversion Tools 2.21**。純正データを初回抽出する場合は、ETS2 1.62 のアーカイブに対応する **SCS Extractor** も用意します。
- 抽出・ビルド用の空き容量。純正データの抽出には、一時領域に最大 24 GiB の空きが必要です。作業ファイルと出力の容量も確保してください。

## 設定と生成

1. ZIP を書き込み可能なローカルフォルダに展開します。
2. `setup.bat` を実行します。検出されたパスを選択し、見つからない項目を入力します。手動設定は初回に `M` を選び、生成された `config.json` を編集してから再度 `setup.bat` を実行します。
3. `build.bat` を実行します。生成先は `output/EUZO_AERO_ACE.scs` です。内容が異なる同名ファイルは `output/backup/` に退避します。
4. SCS を ETS2 ユーザーデータフォルダの `mod` にコピーします。ゲームを起動し、MOD マネージャーで有効にします。

新規車両ではフロント・リア・サイドの EUZO ロゴは未装着です。アクセサリー画面で各位置の EUZO ロゴとロゴなしを個別に切り替えられます。フロントガラスの ❖ は従来どおり別のスロットから選べます。

| 設定 | 指定するパス |
| --- | --- |
| `game` | ゲームの SCS があるインストールフォルダ |
| `stock` | 純正抽出データ用の専用フォルダ。ビルダー・ゲームとは別に用意し、配下の `current` が使用されます |
| `blender` | Blender 3.6.23 の `blender.exe` |
| `pix` | `converter_pix.exe` |
| `extractor` | `scs_extractor.exe`。必要な純正データが既に揃っていれば空欄可 |
| `conversion` | SCS Conversion Tools 2.21 のルート。`base` と `bin` を含むフォルダ |
| `user_data` | ETS2 ユーザーデータフォルダ。手動導入先の目安 |

BAT から起動する場合、`config.json` のパス欄は `"stock": "D:\ets_Tools\stock"` のように区切りを1つのバックスラッシュで記入できます。スラッシュおよび標準 JSON の二重バックスラッシュにも対応します。`work`、`temp`、`logs`、`output` の設定はテンプレートの値を使用してください。

## エラーと作業ファイル

- `Missing game archive` が出たら、ゲームのバージョン、Coaches DLC のインストール、`game` の指定を確認します。
- 抽出に失敗したら、ツールのパス、対応バージョン、空き容量を確認します。別のゲーム版から取り出したデータは混在させず、`stock` に新しい専用フォルダを指定してください。
- セットアップとビルドは開始時にログを作成します。失敗した場合は、表示された `logs/run-*.log` と `work` 内の工程ログを確認してください。ビルドは毎回新しい作業フォルダで開始します。
- 強制終了後に `work/.builder.lock` が残った場合は、ビルダーが停止していることを確認してからそのファイルを削除してください。

テクスチャを差し替える場合は [テクスチャガイド](TEXTURE_GUIDE.ja.md) を参照してください。
