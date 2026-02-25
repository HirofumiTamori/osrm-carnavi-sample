# Quickstart: 走行モード選択（自動車・自転車・徒歩）

**Date**: 2026-02-20
**Feature**: 002-transport-mode

`001-osrm-route-display` の quickstart.md を継承し、自転車・徒歩サーバーの起動手順を追加する。

## 前提条件

- Python 3.12.x
- uv（パッケージマネージャー）
- Docker（OSRM サーバー用 × 3）
- モダンブラウザ（Chrome, Firefox, Edge, Safari）

## セットアップ

### 1. Python 環境構築

```bash
uv sync
```

### 2. OSRM サーバーの起動（3モード分）

日本の地図データを使って自動車・自転車・徒歩それぞれの OSRM サーバーを起動する。

#### 2-1. 地図データのダウンロード（初回のみ）

```bash
mkdir -p osrm-data/car osrm-data/bike osrm-data/foot

# 関東地方の OSM データをダウンロード（3モードで共有）
wget -P osrm-data/ https://download.geofabrik.de/asia/japan/kanto-latest.osm.pbf
```

#### 2-2. 自動車データの前処理（初回のみ）

```bash
cd osrm-data/car
cp ../kanto-latest.osm.pbf .

docker run -t -v $(pwd):/data ghcr.io/project-osrm/osrm-backend \
  osrm-extract -p /opt/car.lua /data/kanto-latest.osm.pbf
docker run -t -v $(pwd):/data ghcr.io/project-osrm/osrm-backend \
  osrm-partition /data/kanto-latest.osrm
docker run -t -v $(pwd):/data ghcr.io/project-osrm/osrm-backend \
  osrm-customize /data/kanto-latest.osrm
cd ../..
```

#### 2-3. 自転車データの前処理（初回のみ）

```bash
cd osrm-data/bike
cp ../kanto-latest.osm.pbf .

docker run -t -v $(pwd):/data ghcr.io/project-osrm/osrm-backend \
  osrm-extract -p /opt/bicycle.lua /data/kanto-latest.osm.pbf
docker run -t -v $(pwd):/data ghcr.io/project-osrm/osrm-backend \
  osrm-partition /data/kanto-latest.osrm
docker run -t -v $(pwd):/data ghcr.io/project-osrm/osrm-backend \
  osrm-customize /data/kanto-latest.osrm
cd ../..
```

#### 2-4. 徒歩データの前処理（初回のみ）

```bash
cd osrm-data/foot
cp ../kanto-latest.osm.pbf .

docker run -t -v $(pwd):/data ghcr.io/project-osrm/osrm-backend \
  osrm-extract -p /opt/foot.lua /data/kanto-latest.osm.pbf
docker run -t -v $(pwd):/data ghcr.io/project-osrm/osrm-backend \
  osrm-partition /data/kanto-latest.osrm
docker run -t -v $(pwd):/data ghcr.io/project-osrm/osrm-backend \
  osrm-customize /data/kanto-latest.osrm
cd ../..
```

#### 2-5. 各サーバーの起動

```bash
# 自動車（ポート5000）
docker run -d -p 5000:5000 -v $(pwd)/osrm-data/car:/data \
  ghcr.io/project-osrm/osrm-backend \
  osrm-routed --algorithm mld /data/kanto-latest.osrm

# 自転車（ポート5001）
docker run -d -p 5001:5000 -v $(pwd)/osrm-data/bike:/data \
  ghcr.io/project-osrm/osrm-backend \
  osrm-routed --algorithm mld /data/kanto-latest.osrm

# 徒歩（ポート5002）
docker run -d -p 5002:5000 -v $(pwd)/osrm-data/foot:/data \
  ghcr.io/project-osrm/osrm-backend \
  osrm-routed --algorithm mld /data/kanto-latest.osrm
```

### 3. 設定ファイルの確認

`config.json` のデフォルト設定（`001` から拡張）:

```json
{
  "osrm_host": "localhost",
  "car_port": 5000,
  "bike_port": 5001,
  "walk_port": 5002,
  "map_center_lat": 35.681,
  "map_center_lng": 139.767,
  "map_zoom": 11
}
```

OSRM サーバーが別のホストにある場合は `osrm_host` を変更する。
ポートを変更した場合は対応する `*_port` を変更する。

### 4. アプリケーションの起動

```bash
uv run uvicorn src.main:app --reload --port 8000
```

### 5. ブラウザでアクセス

`http://localhost:8000` を開く。

## 使い方

1. 地図上部中央に「🚗 自動車 / 🚲 自転車 / 🚶 徒歩」のラジオボタンが表示される
2. ラジオボタンで走行モードを選択する（デフォルト: 自動車）
3. 地図上をクリックして始点（緑マーカー）を設定する
4. 別の位置をクリックして終点（赤マーカー）を設定する
5. 選択したモードで経路が自動計算・表示される
6. ラジオボタンを切り替えると、同じ始点・終点で自動的にリルートされる

## テストの実行

```bash
# 全テスト
uv run pytest

# E2E テストのみ
uv run pytest -m e2e -v

# 契約テスト（各 OSRM サーバー起動時）
uv run pytest tests/contract/ -v
```

## サーバー疎通確認

```bash
# 自動車
curl "http://localhost:5000/route/v1/driving/139.767,35.681;139.817,35.672?steps=true&geometries=geojson&overview=full"

# 自転車
curl "http://localhost:5001/route/v1/cycling/139.767,35.681;139.817,35.672?steps=true&geometries=geojson&overview=full"

# 徒歩
curl "http://localhost:5002/route/v1/foot/139.767,35.681;139.817,35.672?steps=true&geometries=geojson&overview=full"
```

## トラブルシューティング

- **走行モードのルートが計算されない**: 該当ポートの OSRM サーバーが起動しているか確認する
- **自転車・徒歩サーバーが起動しない**: `osrm-data/bike/` または `osrm-data/foot/` 内に `.osrm` ファイルが存在するか確認する（前処理が必要）
- **ポートが競合する**: `docker ps` で既存コンテナを確認し、使用中のポートを変更してから `config.json` も合わせて更新する
