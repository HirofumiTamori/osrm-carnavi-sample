# Data Model: OSRM リアルタイム経路探索・ルート表示

**Date**: 2026-02-18
**Feature**: 001-osrm-route-display

## Entities

### Point（地点）

地図上の位置を表す座標。

| Field     | Type  | Description      | Constraints          |
|-----------|-------|------------------|----------------------|
| latitude  | float | 緯度             | -90.0 ~ 90.0        |
| longitude | float | 経度             | -180.0 ~ 180.0      |

**用途**: 始点（origin）または終点（destination）として使用。

### Route（ルート）

始点から終点への計算済み経路。

| Field      | Type          | Description              | Source               |
|------------|---------------|--------------------------|----------------------|
| origin     | Point         | 始点座標                 | ユーザー入力         |
| destination| Point         | 終点座標                 | ユーザー入力         |
| geometry   | GeoJSON       | ルート形状の座標列       | OSRM response        |
| distance   | float         | 総距離（メートル）       | OSRM response        |
| duration   | float         | 推定所要時間（秒）       | OSRM response        |
| steps      | list[Step]    | ターンバイターン指示一覧 | OSRM response        |

### Step（ステップ）

ターンバイターン案内の1ステップ。

| Field      | Type   | Description                    | Source        |
|------------|--------|--------------------------------|---------------|
| maneuver   | object | 操作情報（type, modifier）     | OSRM response |
| name       | string | 道路名                         | OSRM response |
| distance   | float  | このステップの距離（メートル） | OSRM response |
| duration   | float  | このステップの所要時間（秒）   | OSRM response |
| location   | Point  | ステップ地点の座標             | OSRM response |

**maneuver.type の主な値**:
- `turn`: 曲がる
- `new name`: 道路名変更
- `depart`: 出発
- `arrive`: 到着
- `merge`, `fork`, `roundabout` 等

**maneuver.modifier の主な値**:
- `left`, `right`, `straight`
- `slight left`, `slight right`
- `sharp left`, `sharp right`
- `uturn`

### AppConfig（アプリケーション設定）

設定ファイル（`config.json`）で管理される設定値。

| Field          | Type   | Description                    | Default                                        |
|----------------|--------|--------------------------------|------------------------------------------------|
| osrm_host      | string | OSRM サーバーのホスト部分      | `localhost`                                    |
| osrm_base_url  | string | OSRM API のベース URL（導出）  | `http://localhost:5000/route/v1/driving`        |
| map_center_lat | float  | 地図初期中心の緯度             | `35.681`                                       |
| map_center_lng | float  | 地図初期中心の経度             | `139.767`                                      |
| map_zoom       | int    | 地図初期ズームレベル           | `11`（東京23区が収まるレベル）                 |

## Relationships

```text
Route 1 --- 1 Point (origin)
Route 1 --- 1 Point (destination)
Route 1 --- * Step
Step  1 --- 1 Point (location)
```

## State Transitions

### アプリケーション状態

```text
[IDLE] --(クリック)--> [ORIGIN_SET]
[ORIGIN_SET] --(クリック)--> [ROUTING]
[ROUTING] --(成功)--> [ROUTE_DISPLAYED]
[ROUTING] --(失敗)--> [ERROR]
[ROUTE_DISPLAYED] --(クリック)--> [ORIGIN_SET] (前回クリア)
[ERROR] --(クリック)--> [ORIGIN_SET] (エラークリア)
```

| State           | Description                          | UI 表示                        |
|-----------------|--------------------------------------|--------------------------------|
| IDLE            | 初期状態、入力待ち                   | 地図のみ表示                   |
| ORIGIN_SET      | 始点設定済み、終点待ち               | 始点マーカー表示               |
| ROUTING         | 経路探索中                           | ローディング表示               |
| ROUTE_DISPLAYED | ルート表示完了                       | ルート線+マーカー+情報+ステップ|
| ERROR           | エラー発生                           | エラーメッセージ表示           |
