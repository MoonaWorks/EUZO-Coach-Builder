# EUZO Coach Builder 0.1.0

## Video guide

[Watch the video guide on YouTube](https://www.youtube.com/watch?v=oDQup0jVb2U)
- Public access and distribution may be suspended or discontinued without prior notice in the event of harassment, abuse, or other disruptive behavior.
- 
## 説明動画

[YouTubeで説明動画を見る](https://www.youtube.com/watch?v=oDQup0jVb2U)

- 嫌がらせ、荒らし行為、その他の迷惑行為が確認された場合、予告なく公開・配布を停止または終了することがあります。

Created by **MoonaWorks**

An unofficial MOD creation kit for Euro Truck Simulator 2 (ETS2) 1.62 with Coaches DLC.

## About

- Creates an AERO ACE-inspired coach based on the original MAN Coach.
- Not an exact reproduction of the real vehicle.
- Retains the original MAN Coach interior.
- Uses game data from your own ETS2 installation.
- No original game archives or pre-built MODs are included.

## System requirements

- Windows 64-bit
- Windows PowerShell
- Yu Gothic UI font
- Euro Truck Simulator 2 1.62
- Coaches DLC
- Sufficient disk space (up to 24 GiB of temporary space for extraction, plus working and output space)

## Required tools and download links

External tools are not included in this package. Download and prepare them separately.

| Tool | Required version | Download |
|---|---|---|
| Blender | 3.6.23 LTS | [Official download](https://www.blender.org/download/lts/3-6/) |
| ConverterPIX | Windows x64 | [Download converter_pix.exe](https://github.com/mwl4/ConverterPIX/raw/master/bin/win_x64/converter_pix.exe) |
| SCS Conversion Tools | 2.21 | [Official download](https://modding.scssoft.com/wiki/Documentation/Tools/Conversion_Tools) |
| SCS Extractor | 1.55+ / 64-bit | [Official download](https://modding.scssoft.com/wiki/Documentation/Tools/Game_Archive_Extractor) |

Select the specified versions.

The builder uses Python 3.10 and NumPy 1.23.5 bundled with Blender 3.6.23.

## How to use

### Step 1 — Download and extract

Download `EUZO-Coach-Builder_0.1.0.zip` from Assets below and extract it to a writable local folder.

### Step 2 — Prepare the external tools

- Install or extract Blender 3.6.23.
- Download `converter_pix.exe`.
- Extract SCS Conversion Tools 2.21.
- Extract `scs_extractor.exe`.

### Step 3 — Setup

Run `setup.bat`.

Select the detected paths or enter the missing paths manually.

| Setting | Required path |
|---|---|
| `game` | ETS2 installation folder containing the original SCS archives |
| `stock` | Separate folder for extracted game data |
| `blender` | Full path to `blender.exe` |
| `pix` | Full path to `converter_pix.exe` |
| `extractor` | Full path to `scs_extractor.exe` |
| `conversion` | SCS Conversion Tools root folder containing `base` and `bin` |
| `user_data` | ETS2 user data folder |

The following original game archives are required:

- `base.scs`
- `base_share.scs`
- `base_vehicle.scs`
- `def.scs`
- `dlc_bus.scs`

For manual configuration, select `M` during initial setup, edit the generated `config.json`, and run `setup.bat` again.

### Step 4 — Build

Run `build.bat`.

The builder extracts and processes the required game data and generates the MOD automatically.

Output file:

`output/EUZO_AERO_ACE.scs`

### Step 5 — Install the MOD

Copy `EUZO_AERO_ACE.scs` to your ETS2 `mod` folder.

Launch ETS2 and enable the MOD in the MOD Manager.

## Documentation

- [English README](../../blob/main/README.md)
- [Terms of use and disclaimer](../../blob/main/LICENSE.md)
- [Rights notice](../../blob/main/NOTICE.md)

## Terms and support

- Personal use and modification for personal use are permitted.
- Redistribution of the kit, modified versions and generated MODs is prohibited.
- Provided AS IS, without warranty.
- No support is provided.
- No plans to support other ETS2 versions.

This project is unofficial and is not affiliated with or endorsed by SCS Software or any real-world vehicle manufacturer.

**Download: EUZO-Coach-Builder_0.1.0.zip**

---

# 日本語

制作：**MoonaWorks**

ETS2 1.62（Coaches DLC必須）向けの非公式MOD作成キットです。

## 概要

- 純正MAN CoachをベースとしたAERO ACE風の車両を生成します。
- 実車の完全再現ではありません。
- 内装は純正MAN Coachのままです。
- 利用者自身のゲームデータを使用します。
- 純正ゲームデータおよび生成済みMODは同梱していません。

## 必要環境

- Windows 64ビット
- Windows PowerShell
- Yu Gothic UIフォント
- Euro Truck Simulator 2 1.62
- Coaches DLC
- 十分な空き容量（抽出用の一時領域に最大24 GiB、および作業・出力用の容量）

## 必要な外部ツールとダウンロード先

外部ツールは同梱していません。各自でダウンロードして用意してください。

| ツール | 必要バージョン | ダウンロード先 |
|---|---|---|
| Blender | 3.6.23 LTS | [公式ダウンロード](https://www.blender.org/download/lts/3-6/) |
| ConverterPIX | Windows x64 | [converter_pix.exeをダウンロード](https://github.com/mwl4/ConverterPIX/raw/master/bin/win_x64/converter_pix.exe) |
| SCS Conversion Tools | 2.21 | [公式ダウンロード](https://modding.scssoft.com/wiki/Documentation/Tools/Conversion_Tools) |
| SCS Extractor | 1.55以降対応・64ビット版 | [公式ダウンロード](https://modding.scssoft.com/wiki/Documentation/Tools/Game_Archive_Extractor) |

指定されたバージョンを使用してください。

Python 3.10およびNumPy 1.23.5は、Blender 3.6.23に同梱されているものを使用します。

## 使用方法（HOW TO USE）

### STEP 1 — ダウンロードと解凍

下部のAssetsから `EUZO-Coach-Builder_0.1.0.zip` をダウンロードし、書き込み可能なローカルフォルダへ解凍します。

### STEP 2 — 外部ツールの準備

- Blender 3.6.23をインストール、または展開します。
- `converter_pix.exe` をダウンロードします。
- SCS Conversion Tools 2.21を展開します。
- `scs_extractor.exe` を展開します。

### STEP 3 — 初期設定

`setup.bat` を実行します。

自動検出されたパスを選択し、検出されなかった項目は手動で指定してください。

| 設定項目 | 指定する場所 |
|---|---|
| `game` | 純正SCSファイルがあるETS2インストールフォルダ |
| `stock` | 純正データ抽出用の専用フォルダ |
| `blender` | `blender.exe` のフルパス |
| `pix` | `converter_pix.exe` のフルパス |
| `extractor` | `scs_extractor.exe` のフルパス |
| `conversion` | `base` と `bin` を含むConversion Toolsのルートフォルダ |
| `user_data` | ETS2ユーザーデータフォルダ |

必要な純正SCSファイルは以下のとおりです。

- `base.scs`
- `base_share.scs`
- `base_vehicle.scs`
- `def.scs`
- `dlc_bus.scs`

手動設定する場合は、初回セットアップで `M` を選択し、生成された `config.json` を編集してから再度 `setup.bat` を実行してください。

### STEP 4 — MODの生成

`build.bat` を実行します。

必要な純正データの抽出・加工・変換が行われ、MODが自動生成されます。

生成先：

`output/EUZO_AERO_ACE.scs`

### STEP 5 — MODの導入

生成された `EUZO_AERO_ACE.scs` をETS2の `mod` フォルダへコピーします。

ETS2を起動し、MODマネージャーで有効にしてください。

## 関連ドキュメント

- [日本語README](../../blob/main/README.ja.md)
- [利用条件・免責事項](../../blob/main/LICENSE.ja.md)
- [権利関係の通知](../../blob/main/NOTICE.ja.md)
- [テクスチャ変更ガイド](../../blob/main/TEXTURE_GUIDE.ja.md)

## 利用条件・サポート

- 個人利用および個人利用のための改変は許可します。
- キット・改変版・生成されたMODの再配布は禁止します。
- 本プログラムは無保証で提供します。
- サポートは一切行いません。
- ETS2 1.62以外への対応予定はありません。

本プロジェクトは非公式であり、SCS Softwareおよび実在する車両メーカーとの提携・公認関係はありません。

**ダウンロード：EUZO-Coach-Builder_0.1.0.zip**
