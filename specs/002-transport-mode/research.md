# Research: 走行モード選択（自動車・自転車・徒歩）

**Date**: 2026-02-20
**Feature**: 002-transport-mode

## R1: 走行モード別 OSRM サーバーの構成

**Decision**: 同一ホスト上の異なるポートで3つの OSRM サーバーを起動する

**Rationale**:
- spec.md が「自動車: ポート5000、自転車: ポート5001、徒歩: ポート5002」を前提としている
- OSRM は1プロセスにつき1プロファイルのみ対応するため、モードごとに別サーバーが必要
- 既存の `001` アーキテクチャ（ブラウザから OSRM へ直接通信）を維持できる

**Alternatives considered**:
- 単一 OSRM サーバーに複数プロファイル: OSRM v5 は非対応
- Python バックエンドプロキシ経由でモード切替: 不要な複雑さの追加

## R2: OSRM URL パスのプロファイル名

**Decision**: 各モードの OSRM URL パスを以下とする

| モード | ポート | URL パス |
|--------|--------|----------|
| 自動車 | 5000   | `/route/v1/driving` |
| 自転車 | 5001   | `/route/v1/cycling` |
| 徒歩   | 5002   | `/route/v1/foot` |

**Rationale**:
- OSRM の標準 Lua プロファイル名に対応（`car.lua` → `driving`、`bicycle.lua` → `cycling`、`foot.lua` → `foot`）
- 既存の `001` が `/route/v1/driving` を使用しており、一貫したパターン

**Alternatives considered**:
- `bicycle` / `walking`: OSRM 公式プロファイルと異なるため不採用

## R3: config.json の拡張方式

**Decision**: 既存の `osrm_host` を保持し、モードごとのポートを追加する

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

**Rationale**:
- 既存の `osrm_host` との後方互換性を維持できる
- ホストを変える場合は1か所だけ変更すればよい（全モードで共通ホスト）
- ポートのみ変える場合は個別に変更可能

**Alternatives considered**:
- モードごとに完全な URL を個別設定: 設定が冗長になりホストの変更時に複数箇所の修正が必要

## R4: フロントエンドのラジオボタン実装方式

**Decision**: `001` の避高速道路チェックボックスと同じパターンを踏襲する

- `change` イベントリスナーで `clearRouteOnly()` → `doRouting()` を呼び出す
- `ROUTING` 状態では無視する（avoid-highway と同一ロジック）
- ラジオボタンの選択値から対応する OSRM ベース URL を選択する JS マップを用意する

**Rationale**:
- 既存のコードパターンとの一貫性（読みやすさ・保守性）
- `clearRouteOnly()` が既にマーカーを保持してルートのみクリアする機能を持つ
- 状態管理ロジックへの変更が最小限

## R5: ラジオボタン UI の配置

**Decision**: 地図上部中央（`top: 10px; left: 50%; transform: translateX(-50%)`）のオーバーレイパネル

**Rationale**:
- 「高速道路を使わない」チェックボックス（左上）と競合しない
- 画面上部中央は走行モード選択という「主要な操作」に適した視認性の高い位置
- 既存の `#info-panel`（右上）・`#route-options`（左上）・`#error-panel`（上部中央）と重ならない配置が必要

**Alternatives considered**:
- 左上（#route-options と同じ位置）: 既存パネルと重なる
- 右上（#info-panel と同じ位置）: ルート情報と混在する
