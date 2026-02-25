# Research: OSRM リアルタイム経路探索・ルート表示

**Date**: 2026-02-18
**Feature**: 001-osrm-route-display

## R1: Web フレームワーク選定

**Decision**: FastAPI を採用する

**Rationale**:
- Python の型ヒントを活かした記述ができ、コードの可読性が高い
- Jinja2Templates によるテンプレート配信が可能（jinja2 パッケージ追加）
- StaticFiles マウントで静的ファイル配信に対応
- 将来的に API エンドポイント追加時に Swagger UI 自動生成が活用できる
- 非同期対応により OSRM プロキシ等の拡張にも対応可能
- uvicorn をランナーとして使用

**Alternatives considered**:
- Flask: シンプルだが型ヒント統合が弱く、非同期対応が限定的
- http.server (stdlib): テンプレート機能がなく設定注入が困難
- Starlette: FastAPI のベースだが単体利用のメリットが薄い

## R2: 地図表示ライブラリ

**Decision**: Leaflet.js を採用する

**Rationale**:
- OSS（BSD-2-Clause）でライセンス要件を満たす
- OpenStreetMap タイルとの標準的な組み合わせ
- 軽量（約 42KB gzip）でモバイルフレンドリー
- ドラッグスクロール・マウスホイールズームを標準サポート
- マーカー、ポリライン、ポップアップの API が直感的

**Alternatives considered**:
- OpenLayers: 高機能だが学習コストが高く、サンプルとして冗長
- Mapbox GL JS: 商用ライセンス/API キーが必要
- Google Maps API: 有料 API キーが必要、OSS 制約に反する

## R3: OSRM API 通信方式

**Decision**: ブラウザから OSRM HTTP API に直接通信する

**Rationale**:
- OSRM はデフォルトで CORS ヘッダーを返すため、
  ブラウザからの直接アクセスが可能
- Python バックエンドをプロキシにする必要がなく、構成がシンプル
- レイテンシが低い（中間サーバーを経由しない）
- サンプルプロジェクトとして通信フローが明確

**Alternatives considered**:
- Python バックエンドプロキシ経由: 不要な複雑さの追加
- WebSocket: OSRM は HTTP API のみ提供、不適合

## R4: OSRM API レスポンス形式

**Decision**: OSRM Route Service v1 を使用し、
`steps=true&geometries=geojson&overview=full` パラメータで呼び出す

**Rationale**:
- `steps=true`: ターンバイターン指示の取得に必須
- `geometries=geojson`: Leaflet の GeoJSON レイヤーと直接互換
- `overview=full`: ルート全体の形状を高精度で取得
- レスポンスに distance（メートル）、duration（秒）が含まれる

**Alternatives considered**:
- `geometries=polyline`: デコードが必要、GeoJSON より複雑
- `overview=simplified`: 精度が低下し、道路との乖離が発生しうる

## R5: 設定ファイル形式

**Decision**: JSON 設定ファイル（`config.json`）を採用する

**Rationale**:
- Python 標準ライブラリのみで読み込み可能（追加依存なし）
- フロントエンドでも直接読み込み可能
- サンプルプロジェクトとして最もシンプル

**Alternatives considered**:
- YAML: PyYAML の追加依存が必要
- TOML: Python 3.11+ で標準対応だが、JS 側での読み込みが困難
- 環境変数のみ: ユーザーにとって設定変更が直感的でない

## R6: Python パッケージ管理

**Decision**: uv を使用し、Python 3.12.x で開発する

**Rationale**:
- ユーザー指定の環境要件
- uv は高速なパッケージ解決と仮想環境管理を提供
- Python 3.12 は安定版で主要ライブラリの互換性が確保されている

**Alternatives considered**:
- Python 3.13: 一部ライブラリの互換性問題があるため見送り（ユーザー判断）
- pip + venv: uv が指定されているため不採用

## R7: テストフレームワーク

**Decision**: pytest を採用する

**Rationale**:
- Python テストの事実上の標準
- FastAPI の TestClient（httpx ベース）との統合が容易
- フィクスチャ、パラメタライズなどの機能が充実
- モック（pytest-mock / unittest.mock）との組み合わせが簡単

**Alternatives considered**:
- unittest: pytest より冗長、フィクスチャ機能が貧弱
- nose2: メンテナンス状況が不安定

## R8: フロントエンド構成

**Decision**: 単一 HTML ファイル + インライン JavaScript（CDN 経由 Leaflet）

**Rationale**:
- サンプルプロジェクトとして最もシンプルな構成
- ビルドツール（webpack, vite 等）が不要
- FastAPI の Jinja2Templates で OSRM URL を注入可能
- Leaflet は CDN から読み込み、npm/node.js 依存を完全に排除
- npm サプライチェーン攻撃（悪意あるパッケージ混入）のリスクを回避
- CDN 読み込みには SRI（Subresource Integrity）ハッシュを付与し、
  改ざん検出を行う

**Alternatives considered**:
- React/Vue + ビルドツール: サンプルとして過剰な複雑さ、
  npm 依存によるサプライチェーンリスクも増大
- 複数 JS ファイル分割: 規模が小さいため不要
- npm で Leaflet をインストール: サプライチェーン攻撃リスク、
  ビルドツール必須化による複雑さ増大のため不採用
