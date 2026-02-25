# API Contracts: OSRM リアルタイム経路探索・ルート表示

**Date**: 2026-02-18
**Feature**: 001-osrm-route-display

## 1. FastAPI エンドポイント（Python バックエンド）

### GET / — メインページ配信

HTML テンプレートを描画し、設定値を注入して返す。

**Response**: `text/html`（Jinja2 テンプレート描画結果）

テンプレートに注入される変数:
- `osrm_base_url`: OSRM API のベース URL
- `map_center_lat`: 初期中心緯度
- `map_center_lng`: 初期中心経度
- `map_zoom`: 初期ズームレベル

### GET /config — 設定値 API（オプション）

フロントエンドから設定値を取得するための JSON エンドポイント。

**Response**: `application/json`

```json
{
  "osrm_base_url": "http://localhost:5000/route/v1/driving",
  "map_center": [35.681, 139.767],
  "map_zoom": 11
}
```

## 2. OSRM Route Service v1（外部 API）

ブラウザの JavaScript から直接呼び出す。

### GET {osrm_base_url}/{longitude1},{latitude1};{longitude2},{latitude2}

**Query Parameters**:

| Parameter   | Type   | Required | Value          | Description              |
|-------------|--------|----------|----------------|--------------------------|
| steps       | string | Yes      | `true`         | ターンバイターン指示取得 |
| geometries  | string | Yes      | `geojson`      | 形状フォーマット         |
| overview    | string | Yes      | `full`         | ルート概要の詳細度       |

**Request Example**:

```
http://localhost:5000/route/v1/driving/139.767,35.681;139.817,35.672?steps=true&geometries=geojson&overview=full
```

**注意**: OSRM は座標を `longitude,latitude` の順で受け取る。

**Success Response** (HTTP 200):

```json
{
  "code": "Ok",
  "routes": [
    {
      "geometry": {
        "type": "LineString",
        "coordinates": [[139.767, 35.681], ...]
      },
      "distance": 5432.1,
      "duration": 612.3,
      "legs": [
        {
          "steps": [
            {
              "maneuver": {
                "type": "depart",
                "modifier": "right",
                "location": [139.767, 35.681]
              },
              "name": "中央通り",
              "distance": 234.5,
              "duration": 28.1
            }
          ]
        }
      ]
    }
  ],
  "waypoints": [
    {
      "name": "中央通り",
      "location": [139.767, 35.681]
    }
  ]
}
```

**Error Responses**:

| code            | HTTP Status | Description               |
|-----------------|-------------|---------------------------|
| `Ok`            | 200         | 正常                      |
| `InvalidUrl`    | 400         | URL フォーマット不正      |
| `InvalidQuery`  | 400         | クエリパラメータ不正      |
| `NoRoute`       | 200         | 経路が見つからない        |
| `NoSegment`     | 200         | 最寄りの道路が見つからない|

**注意**: `NoRoute` と `NoSegment` は HTTP 200 で返るが、
`code` フィールドで判別する必要がある。
