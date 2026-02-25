# Implementation Plan: OSRM リアルタイム経路探索・ルート表示

**Branch**: `001-osrm-route-display` | **Date**: 2026-02-18 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-osrm-route-display/spec.md`

## Summary

OSRM を利用したリアルタイム経路探索 Web アプリケーションを構築する。
Leaflet.js で地図を表示し、ユーザーのクリックで始点・終点を指定、
OSRM Route Service v1 で経路を計算し、ルート線・距離・所要時間・
ターンバイターン案内をポップアップで表示する。
FastAPI（Python 3.12）で設定管理と HTML 配信を担い、
フロントエンドの JavaScript が OSRM API と直接通信する構成。

## Technical Context

**Language/Version**: Python 3.12.x（uv 管理）+ JavaScript（フロントエンド）
**Primary Dependencies**: FastAPI, uvicorn, jinja2, Leaflet.js（CDN）
**Storage**: N/A（永続化不要、設定は config.json）
**Testing**: pytest, httpx（FastAPI TestClient）
**Target Platform**: モダンブラウザ（Chrome, Firefox, Edge, Safari 最新2版）
**Project Type**: Web application（Python バックエンド + HTML/JS フロントエンド）
**Performance Goals**: 地図操作 60fps、経路探索応答 3秒以内
**Constraints**: OSRM サーバー（Docker）が localhost:5000 で稼働前提
**Scale/Scope**: サンプルプロジェクト、シングルユーザー利用想定

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Routing Accuracy First | PASS | OSRM の steps 応答をそのまま使用、座標丸め処理なし、GeoJSON 形式で精度維持 |
| II. Performance & Responsiveness | PASS | 経路探索 3秒以内（SC-002）、地図 60fps 目標、ブラウザ直接通信でレイテンシ最小化 |
| III. Test-First | PASS | pytest でテスト先行、OSRM 通信はモック、既知座標ペアの回帰テスト実施 |
| IV. Simplicity & Sample Quality | PASS | 単一 HTML + 最小限 JS、FastAPI で設定注入、CDN Leaflet で npm 不要 |
| V. OSRM Integration Integrity | PASS | OSRM v1 API 使用を文書化、契約テスト実施、接続先は config.json で外部化 |
| Technology: Docker OSRM | PASS | quickstart.md に Docker 手順記載 |
| Technology: OSS ライセンス | PASS | Leaflet (BSD-2), FastAPI (MIT), OpenStreetMap (ODbL) |
| Technology: HTTPS | NOTE | ローカル開発では HTTP 使用。本番デプロイ時はリバースプロキシで HTTPS 対応 |
| Technology: 機密情報 | PASS | API キー不要、config.json に機密情報なし |

## Project Structure

### Documentation (this feature)

```text
specs/001-osrm-route-display/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── api.md           # Phase 1 output
└── tasks.md             # Phase 2 output (/speckit.tasks)
```

### Source Code (repository root)

```text
src/
├── __init__.py
├── main.py              # FastAPI アプリケーション、ルート定義
├── config.py            # 設定ファイル読み込み
├── templates/
│   └── index.html       # Jinja2 テンプレート（地図 + JS）
└── static/              # 静的ファイル（必要に応じて）

tests/
├── __init__.py
├── test_main.py         # FastAPI エンドポイントテスト
├── test_config.py       # 設定読み込みテスト
└── contract/
    └── test_osrm.py     # OSRM API 契約テスト

config.json              # アプリケーション設定
pyproject.toml           # Python プロジェクト定義（uv）
```

**Structure Decision**: Web application 構成を採用。
ただし、フロントエンドはビルドツール不要の単一 HTML テンプレートとし、
JavaScript は Leaflet CDN + インラインスクリプトで構成する。
Python バックエンドは FastAPI で HTML 配信と設定管理を担う。
OSRM API との通信はブラウザの JavaScript から直接行う。

## Complexity Tracking

> **No Constitution Check violations. This section is intentionally empty.**
