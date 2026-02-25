# Quickstart: OSRM リアルタイム経路探索・ルート表示

**Date**: 2026-02-18
**Feature**: 001-osrm-route-display

## 前提条件

- Python 3.12.x
- uv（パッケージマネージャー）
- Docker（OSRM サーバー用）
- モダンブラウザ（Chrome, Firefox, Edge, Safari）

## セットアップ

### 1. リポジトリのクローンと Python 環境構築

```bash
git clone <repository-url>
cd osrm-carnavi-sample
git checkout 001-osrm-route-display

# uv で仮想環境を作成し依存をインストール
uv sync
```

### 2. OSRM サーバーの起動

日本の地図データを使用して OSRM サーバーを Docker で起動する。

```bash
# 日本の OSM データをダウンロード（初回のみ）
mkdir -p osrm-data
cd osrm-data
wget https://download.geofabrik.de/asia/japan/kanto-latest.osm.pbf

# OSRM データの前処理（初回のみ）
docker run -t -v $(pwd):/data ghcr.io/project-osrm/osrm-backend \
  osrm-extract -p /opt/car.lua /data/kanto-latest.osm.pbf
docker run -t -v $(pwd):/data ghcr.io/project-osrm/osrm-backend \
  osrm-partition /data/kanto-latest.osrm
docker run -t -v $(pwd):/data ghcr.io/project-osrm/osrm-backend \
  osrm-customize /data/kanto-latest.osrm

# OSRM サーバー起動
docker run -t -d -p 5000:5000 -v $(pwd):/data \
  ghcr.io/project-osrm/osrm-backend \
  osrm-routed --algorithm mld /data/kanto-latest.osrm
cd ..
```

### 3. 設定ファイルの確認

`config.json` のデフォルト設定:

```json
{
  "osrm_host": "localhost",
  "map_center_lat": 35.681,
  "map_center_lng": 139.767,
  "map_zoom": 11
}
```

OSRM サーバーが別のホストにある場合は `osrm_host` を変更する。

### 4. アプリケーションの起動

```bash
uv run uvicorn src.main:app --reload --port 8000
```

### 5. ブラウザでアクセス

`http://localhost:8000` を開く。

## 使い方

1. 地図が東京駅近辺を中心に表示される
2. 地図上の任意の位置をクリック → 始点マーカー（緑）が表示される
3. 別の位置をクリック → 終点マーカー（赤）が表示され、
   自動的に経路が計算される
4. ルート線、総距離・所要時間、ターンバイターン案内が表示される
5. 再度クリックすると前回のルートがクリアされ、
   新しい始点として設定される

## テストの実行

```bash
uv run pytest
```

## トラブルシューティング

- **地図が表示されない**: ブラウザのコンソールでネットワークエラーを確認。
  OpenStreetMap タイルサーバーへのアクセスが必要。
- **ルートが計算されない**: OSRM サーバーが起動しているか確認。
  `curl http://localhost:5000/route/v1/driving/139.767,35.681;139.817,35.672`
  で応答を確認する。
- **設定変更が反映されない**: `config.json` を編集後、
  アプリケーションを再起動する。
