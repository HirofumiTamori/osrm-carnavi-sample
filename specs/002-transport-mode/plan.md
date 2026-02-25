# Implementation Plan: 走行モード選択（自動車・自転車・徒歩）

**Branch**: `002-transport-mode` | **Date**: 2026-02-20 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-transport-mode/spec.md`

## Summary

自動車専用だった OSRM 経路探索を、自転車・徒歩にも対応させる。
ポートが異なる3つの OSRM サーバーそれぞれに対して、
地図上部中央のラジオボタンで走行モードを選択してルーティングを実行する。
モードはセッション中は保持され、ルート表示中に切り替えると自動リルートされる。
変更は `config.json`・`src/config.py`・`src/main.py`・`src/templates/index.html`・
E2E テストに限定され、既存の `001` の構成を最大限に継承する。

## Technical Context

**Language/Version**: Python 3.12.x（uv 管理）+ JavaScript（フロントエンド）
**Primary Dependencies**: FastAPI, uvicorn, jinja2, Leaflet.js（CDN）、pytest, playwright（E2E）
**Storage**: N/A（設定は config.json）
**Testing**: pytest, playwright（E2E）
**Target Platform**: モダンブラウザ（Chrome, Firefox, Edge, Safari 最新2版）
**Project Type**: Web application（Python バックエンド + HTML/JS フロントエンド）
**Performance Goals**: 走行モード切り替えからリルート完了まで3秒以内（SC-001）
**Constraints**: 自動車・自転車・徒歩それぞれの OSRM サーバーが稼働前提
**Scale/Scope**: サンプルプロジェクト、シングルユーザー利用想定

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Routing Accuracy First | PASS | OSRM の応答をそのまま反映、座標変換なし。モードごとに正しい URL パスを使用（driving/cycling/foot） |
| II. Performance & Responsiveness | PASS | モード切り替えからリルートまで3秒以内（SC-001）。既存の直接通信構成を維持 |
| III. Test-First | PASS | E2E テストでモード選択・自動リルートを検証。契約テストを各モードに拡張 |
| IV. Simplicity & Sample Quality | PASS | `clearRouteOnly()` + `doRouting()` の既存パターンを再利用。新規抽象化なし |
| V. OSRM Integration Integrity | PASS | モード別 URL パスを research.md で文書化。contracts/api.md で契約テスト要件を定義 |
| Technology: Docker OSRM | PASS | quickstart.md に3サーバー分の Docker 手順を追記 |
| Technology: OSS ライセンス | PASS | 追加ライブラリなし |
| Technology: HTTPS | NOTE | 001 と同様、ローカル開発は HTTP。本番はリバースプロキシで対応 |
| Technology: 機密情報 | PASS | API キー不要、config.json に機密情報なし |

## Project Structure

### Documentation (this feature)

```text
specs/002-transport-mode/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── api.md           # Phase 1 output
└── tasks.md             # Phase 2 output (/speckit.tasks)
```

### Source Code（変更ファイルのみ）

```text
config.json                    # car_port / bike_port / walk_port を追加

src/
├── config.py                  # car/bike/walk_base_url の導出ロジック追加
├── main.py                    # テンプレートへの3モード URL 注入
└── templates/
    └── index.html             # ラジオボタン UI + モード別 URL 選択 + 自動リルート

tests/
├── test_config.py             # 3モード URL 導出テスト追加
├── test_main.py               # /config エンドポイントの3モード URL 確認テスト追加
├── contract/
│   └── test_osrm.py           # 自転車・徒歩サーバーの契約テスト追加
└── e2e/
    └── test_route_flow.py     # 走行モード選択・切り替えの E2E テスト追加
```

**Structure Decision**: `001` の Web application 構成を維持。
フロントエンドは単一 HTML テンプレートの拡張にとどめ、新規ファイル・モジュールは不要。

## Complexity Tracking

> **No Constitution Check violations. This section is intentionally empty.**
