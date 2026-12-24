# EUZO AERO ACE のテクスチャ差し替え

生成先の MOD は `output/EUZO_AERO_ACE.scs` です。試すときは生成物の別コピーで対象DDSを差し替え、MOD内の元のパスとファイル名を維持してください。元のTOBJとマテリアルを使います。

| 対象 | MOD内の保存先 | 解像度 |
|---|---|---|
| 日本プレート（前後共用） | `vehicle/bus/euzocoach/texture/plate/plate_jp.dds` | 512×256 |
| 英国プレート前面（白） | `vehicle/bus/euzocoach/texture/plate/plate_uk_front.dds` | 2048×512 |
| 英国プレート後面（黄） | `vehicle/bus/euzocoach/texture/plate/plate_uk_rear.dds` | 2048×512 |
| フロントのオプションマーク ❖ | `vehicle/bus/euzocoach/texture/badge/badge_yotsubishi.dds` | 256×256 |
| その他のEUZOバッジ | 同じバッジディレクトリの `badge_front_text.dds`、`badge_rear_text.dds`、`badge_side_text.dds` | 各1024×128 |

形式は非圧縮32-bit BGRA DDSです。プレートのアルファは255、バッジは文字またはマークの外側を透明にします。バッジDDSにミップマップを付けて保存してください。イギリス仕様の登録番号を変更するときは前後を同じ番号にそろえてください。

Blender Color Gridは独立した確認用塗装です。`vehicle/bus/euzocoach/paintjob/bl_grid/bl_grid.dds` は4096×2048で、通常ペイントと同じ車体の塗装UVを使用します。

