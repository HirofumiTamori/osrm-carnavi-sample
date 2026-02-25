# API Contracts: 走行モード選択（自動車・自転車・徒歩）

**Date**: 2026-02-20
**Feature**: 002-transport-mode

## 001 からの変更点

`001-osrm-route-display` の contracts/api.md を継承し、以下を変更する。

---

## 1. FastAPI エンドポイント（変更あり）

### GET / — メインページ配信（変更）

テンプレートへの注入変数を拡張する。

**追加される注入変数**:

| 変数名          | 型     | 説明                           | 例                                        |
|----------------|--------|--------------------------------|-------------------------------------------|
| `car_base_url` | string | 自動車 OSRM ベース URL         | `http://localhost:5000/route/v1/driving`  |
| `bike_base_url`| string | 自転車 OSRM ベース URL         | `http://localhost:5001/route/v1/cycling`  |
| `walk_base_url`| string | 徒歩 OSRM ベース URL           | `http://localhost:5002/route/v1/foot`     |

**廃止される注入変数**:
- `osrm_base_url`（`car_base_url` に置き換え）

### GET /config — 設定値 API（変更）

**Response**: `application/json`

```json
{
  "car_base_url": "http://localhost:5000/route/v1/driving",
  "bike_base_url": "http://localhost:5001/route/v1/cycling",
  "walk_base_url": "http://localhost:5002/route/v1/foot",
  "map_center": [35.681, 139.767],
  "map_zoom": 11
}
```

---

## 2. OSRM Route Service v1（モード別エンドポイント）

ブラウザの JavaScript から直接呼び出す。モードによって接続先 URL が異なる。

### 自動車 — GET {car_base_url}/{lng1},{lat1};{lng2},{lat2}

```
http://localhost:5000/route/v1/driving/139.767,35.681;139.817,35.672?steps=true&geometries=geojson&overview=full
```

### 自転車 — GET {bike_base_url}/{lng1},{lat1};{lng2},{lat2}

```
http://localhost:5001/route/v1/cycling/139.767,35.681;139.817,35.672?steps=true&geometries=geojson&overview=full
```

### 徒歩 — GET {walk_base_url}/{lng1},{lat1};{lng2},{lat2}

```
http://localhost:5002/route/v1/foot/139.767,35.681;139.817,35.672?steps=true&geometries=geojson&overview=full
```

**共通クエリパラメータ**（3モード共通、変更なし）:

| Parameter  | Value    | Description              |
|------------|----------|--------------------------|
| steps      | `true`   | ターンバイターン指示取得 |
| geometries | `geojson`| 形状フォーマット         |
| overview   | `full`   | ルート概要の詳細度       |

**注意**: `exclude=motorway` は自動車モードにのみ適用可能。
自転車・徒歩モードに `exclude=motorway` を付与した場合の動作は OSRM サーバー依存。

**レスポンススキーマ**: `001` の contracts/api.md と同一（モードによらず OSRM v1 スキーマは共通）

---

## 3. 契約テスト要件

各モードのサーバーが起動している場合に実行する契約テスト:

| テスト対象              | テストファイル                  | 内容                           |
|-------------------------|---------------------------------|--------------------------------|
| 自動車 OSRM（ポート5000）| `tests/contract/test_osrm.py`  | `001` から継続（変更なし）     |
| 自転車 OSRM（ポート5001）| `tests/contract/test_osrm.py`  | cycling プロファイルの疎通確認 |
| 徒歩 OSRM（ポート5002）  | `tests/contract/test_osrm.py`  | foot プロファイルの疎通確認    |

契約テストはサーバー未起動時は `pytest.mark.skipif` でスキップする。
