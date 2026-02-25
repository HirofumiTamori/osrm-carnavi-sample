# Implementation Plan: マーカードラッグによる自動リルート

**Branch**: `003-draggable-markers` | **Date**: 2026-02-20 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/003-draggable-markers/spec.md`

## Summary

始点・終点マーカーを Leaflet の `draggable: true` オプションで
ドラッグ可能にし、`dragend` イベントでルートを自動再計算する。
変更は `src/templates/index.html` のフロントエンドのみで完結し、
バックエンド変更は不要。既存の `doRouting()` と `clearRouteOnly()` を再利用する。

## Technical Context

**Language/Version**: Python 3.12.x（uv 管理）+ JavaScript（ブラウザ）
**Primary Dependencies**: FastAPI, uvicorn, Jinja2, Leaflet.js 1.9.4（CDN）
**Storage**: N/A
**Testing**: pytest 9.x + playwright（E2E）
**Target Platform**: モダンブラウザ（Chrome, Firefox, Edge, Safari 最新2バージョン）
**Project Type**: Web application（Python バックエンド + Jinja2 テンプレート単一 HTML）
**Performance Goals**: ドロップからリルート完了まで 3 秒以内（Constitution II 準拠）
**Constraints**: 外部ライブラリ追加なし、Leaflet 標準機能のみ使用
**Scale/Scope**: 単一 HTML ファイルへの最小変更

## Constitution Check

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Routing Accuracy First | ✅ PASS | `e.target.getLatLng()` で正確な座標取得、既存 fetchRoute 再利用 |
| II. Performance & Responsiveness | ✅ PASS | `dragend`（ドロップ後1回のみ）でリクエスト発行。ドラッグ中は発火しない |
| III. Test-First | ✅ PASS | E2E テストを実装前に記述する |
| IV. Simplicity & Sample Quality | ✅ PASS | `draggable: true` + `dragend` ハンドラの追加のみ。既存関数を再利用 |
| V. OSRM Integration Integrity | ✅ PASS | API 呼び出しに変更なし。既存契約テストで継続検証 |

**Complexity Violations**: なし

## Project Structure

### Documentation (this feature)

```text
specs/003-draggable-markers/
├── plan.md              ✅ This file
├── spec.md              ✅ Feature specification
├── research.md          ✅ Phase 0 output
├── data-model.md        ✅ Phase 1 output
├── quickstart.md        ✅ Phase 1 output
├── contracts/
│   └── api.md           ✅ Phase 1 output
├── checklists/
│   └── requirements.md  ✅ Spec quality checklist
└── tasks.md             (Phase 2 output — /speckit.tasks で生成)
```

### Source Code (変更対象のみ)

```text
src/
└── templates/
    └── index.html        ← マーカー draggable 化 + dragend ハンドラ追加

tests/
└── e2e/
    └── test_route_flow.py ← E2E テスト追加（ドラッグリルート系）
```

## Implementation Design

### 変更箇所: `src/templates/index.html`

#### 1. originMarker 生成時に `draggable: true` を追加

```js
// 変更前
originMarker = L.marker(e.latlng, { icon: originIcon })
    .addTo(map)
    .bindPopup("始点")
    .openPopup();

// 変更後
originMarker = L.marker(e.latlng, { icon: originIcon, draggable: true })
    .addTo(map)
    .bindPopup("始点")
    .openPopup();
originMarker.on("dragend", onMarkerDragEnd);
```

#### 2. destinationMarker 生成時に `draggable: true` を追加

```js
// 変更前
destinationMarker = L.marker(e.latlng, { icon: destinationIcon })
    .addTo(map)
    .bindPopup("終点");

// 変更後
destinationMarker = L.marker(e.latlng, { icon: destinationIcon, draggable: true })
    .addTo(map)
    .bindPopup("終点");
destinationMarker.on("dragend", onMarkerDragEnd);
```

#### 3. dragend ハンドラ関数の追加

```js
function onMarkerDragEnd(e) {
    const newLatLng = e.target.getLatLng();
    if (e.target === originMarker) {
        originLatLng = newLatLng;
    } else {
        destinationLatLng = newLatLng;
    }
    if (appState === State.ROUTE_DISPLAYED || appState === State.ERROR) {
        clearRouteOnly();
        doRouting();
    }
    // ORIGIN_SET 状態（始点のみ）の場合は座標更新のみ、リルートなし
}
```

#### 4. doRouting() 内でドラッグの有効/無効制御

```js
async function doRouting() {
    appState = State.ROUTING;
    showLoading();
    // ドラッグ無効化
    if (originMarker) originMarker.dragging.disable();
    if (destinationMarker) destinationMarker.dragging.disable();

    try {
        // ... 既存の処理 ...
        appState = State.ROUTE_DISPLAYED;
    } catch (err) {
        hideLoading();
        showError(err.message);
    } finally {
        // ドラッグ再有効化
        if (originMarker) originMarker.dragging.enable();
        if (destinationMarker) destinationMarker.dragging.enable();
    }
}
```

### テスト方針

E2E テスト（Playwright）で以下を検証:

| テスト ID | 内容 |
|----------|------|
| T18 | 始点マーカーをドラッグ → リルートされ info-panel が表示される |
| T19 | 終点マーカーをドラッグ → リルートされ info-panel が表示される |
| T20 | 始点のみの状態で始点マーカーをドラッグ → リルートなし |

Playwright の `drag_to()` または `mouse.move()` + `mouse.up()` でドラッグ操作を再現する。

## Phase 0 Artifacts

- [research.md](research.md) ✅

## Phase 1 Artifacts

- [data-model.md](data-model.md) ✅
- [contracts/api.md](contracts/api.md) ✅
- [quickstart.md](quickstart.md) ✅
