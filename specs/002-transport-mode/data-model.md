# Data Model: 走行モード選択（自動車・自転車・徒歩）

**Date**: 2026-02-20
**Feature**: 002-transport-mode

## 001 からの変更点

`001-osrm-route-display` の data-model.md を継承し、以下を追加・変更する。

---

## 追加エンティティ

### TransportMode（走行モード）

走行モードの選択値を表す列挙型。

| 値       | 表示ラベル | OSRM プロファイル | デフォルトポート |
|----------|-----------|-------------------|-----------------|
| `car`    | 自動車     | `driving`         | 5000            |
| `bike`   | 自転車     | `cycling`         | 5001            |
| `foot`   | 徒歩       | `foot`            | 5002            |

**初期値**: `car`（自動車）

---

## 変更エンティティ

### AppConfig（アプリケーション設定）— 拡張

`001` の AppConfig に走行モード別ポートを追加する。

| Field          | Type   | Description                        | Default                                         |
|----------------|--------|------------------------------------|-------------------------------------------------|
| osrm_host      | string | OSRM サーバーのホスト部分          | `localhost`                                     |
| car_port       | int    | 自動車ルーティングサーバーのポート | `5000`                                          |
| bike_port      | int    | 自転車ルーティングサーバーのポート | `5001`                                          |
| walk_port      | int    | 徒歩ルーティングサーバーのポート   | `5002`                                          |
| car_base_url   | string | 自動車 OSRM ベース URL（導出）     | `http://localhost:5000/route/v1/driving`        |
| bike_base_url  | string | 自転車 OSRM ベース URL（導出）     | `http://localhost:5001/route/v1/cycling`        |
| walk_base_url  | string | 徒歩 OSRM ベース URL（導出）       | `http://localhost:5002/route/v1/foot`           |
| map_center_lat | float  | 地図初期中心の緯度                 | `35.681`                                        |
| map_center_lng | float  | 地図初期中心の経度                 | `139.767`                                       |
| map_zoom       | int    | 地図初期ズームレベル               | `11`                                            |

**注意**: `osrm_base_url`（単一 URL）は廃止し、モードごとの `*_base_url` に置き換える。
後方互換性のため `car_base_url` が `001` の `osrm_base_url` に相当する。

---

## フロントエンド状態の変更

### アプリケーション状態（追加）

`001` の状態遷移は変更なし。走行モードは独立した選択値として管理する。

| 状態変数          | 型            | 説明                         | 初期値 |
|-------------------|---------------|------------------------------|--------|
| `selectedMode`    | TransportMode | 現在選択中の走行モード       | `car`  |
| `modeBaseUrls`    | object        | モード → ベース URL のマップ  | —      |

```js
// modeBaseUrls の構造（Jinja2 で注入）
const modeBaseUrls = {
  car:  "{{ car_base_url }}",
  bike: "{{ bike_base_url }}",
  walk: "{{ walk_base_url }}",
};
```

---

## 継承エンティティ（変更なし）

- **Point（地点）**: 変更なし
- **Route（ルート）**: 変更なし（モードによらず同一スキーマ）
- **Step（ステップ）**: 変更なし
