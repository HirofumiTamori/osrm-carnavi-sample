# Tasks: OSRM リアルタイム経路探索・ルート表示

**Input**: Design documents from `/specs/001-osrm-route-display/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Constitution 原則 III（Test-First）に基づき、テストタスクを含む。

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app (Python backend + HTML/JS frontend)**:
  - Backend: `src/` at repository root
  - Frontend: `src/templates/` (Jinja2)
  - Tests: `tests/` at repository root
  - Config: `config.json` at repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project directory structure per plan.md: `src/`, `src/templates/`, `src/static/`, `tests/`, `tests/contract/`
- [x] T002 Initialize uv project with `pyproject.toml` (Python 3.12, dependencies: fastapi, uvicorn[standard], jinja2, httpx, pytest)
- [x] T003 [P] Create `config.json` with default settings (osrm_host: localhost, map_center_lat: 35.681, map_center_lng: 139.767, map_zoom: 11)
- [x] T004 [P] Create `src/__init__.py` and `tests/__init__.py` and `tests/contract/__init__.py`
- [x] T005 Run `uv sync` to install dependencies and verify environment

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**CRITICAL**: No user story work can begin until this phase is complete

### Tests for Foundation

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T006 [P] Test for config loading in `tests/test_config.py`: config.json 読み込み、デフォルト値、osrm_base_url 導出、ホスト変更時の URL 更新
- [x] T007 [P] Test for FastAPI GET / endpoint in `tests/test_main.py`: HTML レスポンス返却、設定値のテンプレート注入確認
- [x] T008 [P] Test for FastAPI GET /config endpoint in `tests/test_main.py`: JSON レスポンスに osrm_base_url, map_center, map_zoom が含まれること

### Implementation for Foundation

- [x] T009 Implement config loader in `src/config.py`: config.json 読み込み、AppConfig データクラス、osrm_base_url 導出ロジック（osrm_host から URL を構築）
- [x] T010 Implement FastAPI application in `src/main.py`: app 作成、Jinja2Templates 設定、StaticFiles マウント、GET / エンドポイント（テンプレート描画+設定注入）、GET /config エンドポイント（JSON 返却）
- [x] T011 Create base HTML template `src/templates/index.html`: HTML5 構造、Leaflet CSS/JS の CDN 読み込み（SRI ハッシュ付き）、viewport メタタグ、地図コンテナ div（全画面）、Jinja2 変数受け取りブロック
- [x] T012 Verify all foundation tests pass with `uv run pytest tests/test_config.py tests/test_main.py`

**Checkpoint**: FastAPI サーバーが起動し、`http://localhost:8000` で空の HTML ページが表示される。設定値が正しく注入されている。

---

## Phase 3: User Story 1 - 地図の表示と操作 (Priority: P1) MVP

**Goal**: ブラウザで地図が表示され、ドラッグスクロールとマウスホイールズームが動作する

**Independent Test**: `uv run uvicorn src.main:app` でサーバーを起動し、ブラウザで東京駅中心の地図が表示され、ドラッグとズームが操作できることを確認する

### Implementation for User Story 1

- [x] T013 [US1] Implement Leaflet map initialization in `src/templates/index.html`: L.map 作成、OpenStreetMap タイルレイヤー追加、初期中心座標（Jinja2 変数: map_center_lat, map_center_lng）、初期ズームレベル（Jinja2 変数: map_zoom）の設定
- [x] T014 [US1] Configure map interaction in `src/templates/index.html`: dragging 有効化、scrollWheelZoom 有効化、地図コンテナの CSS（width: 100vw, height: 100vh, margin: 0）
- [ ] T015 [US1] Manual verification: ブラウザで地図表示、東京23区が収まる縮尺、ドラッグスクロール、マウスホイールズームの動作確認

**Checkpoint**: ブラウザで東京駅近辺を中心とした地図が全画面表示され、ドラッグとズームが操作できる

---

## Phase 4: User Story 2 - 始点・終点の指定 (Priority: P1)

**Goal**: 地図クリックで始点・終点マーカーを配置できる

**Independent Test**: 地図を2回クリックし、1回目に緑の始点マーカー、2回目に赤の終点マーカーが表示されることを確認する

### Implementation for User Story 2

- [x] T016 [US2] Implement application state management in `src/templates/index.html`: 状態変数（IDLE, ORIGIN_SET, ROUTING, ROUTE_DISPLAYED, ERROR）、始点/終点座標の保持
- [x] T017 [US2] Implement map click handler in `src/templates/index.html`: IDLE 状態でクリック → 始点マーカー（緑）配置、状態を ORIGIN_SET に遷移。ORIGIN_SET 状態でクリック → 終点マーカー（赤）配置
- [x] T018 [US2] Style markers in `src/templates/index.html`: 始点マーカーは緑色アイコン、終点マーカーは赤色アイコン、視覚的に区別可能なデザイン
- [ ] T019 [US2] Manual verification: 地図クリックで始点（緑）→ 終点（赤）マーカーが表示されることを確認

**Checkpoint**: 地図上の2回クリックで始点・終点マーカーが表示され、色で区別できる

---

## Phase 5: User Story 3 - 経路探索とルート表示 (Priority: P1)

**Goal**: 始点・終点指定後に OSRM で経路を計算し、ルート線・距離・所要時間・ターンバイターン案内をポップアップで表示する

**Independent Test**: 始点と終点を指定し、ルート線が道路に沿って表示され、距離・時間・ターンバイターンポップアップが確認できる

### Tests for User Story 3

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T020 [P] [US3] Contract test for OSRM API in `tests/contract/test_osrm.py`: OSRM Route Service v1 のレスポンススキーマ検証（code, routes, geometry, distance, duration, legs.steps フィールドの存在確認）。実 OSRM サーバーが利用可能な場合のみ実行（pytest.mark.skipif）

### Implementation for User Story 3

- [x] T021 [US3] Implement OSRM API call function in `src/templates/index.html`: fetch API で OSRM Route Service v1 を呼び出す関数。URL 構築（osrm_base_url + /lng1,lat1;lng2,lat2）、クエリパラメータ（steps=true, geometries=geojson, overview=full）。注意: OSRM は longitude,latitude 順
- [x] T022 [US3] Implement route polyline drawing in `src/templates/index.html`: OSRM レスポンスの geometry（GeoJSON）を Leaflet の L.geoJSON レイヤーとして地図に追加。ルート線のスタイル設定（色: 青、太さ: 5px、透明度: 0.7）
- [x] T023 [US3] Implement distance/duration display in `src/templates/index.html`: ルート情報パネル（地図上のオーバーレイ）の作成。距離（km 変換、小数点1桁）と所要時間（分変換）の表示
- [x] T024 [US3] Implement turn-by-turn popups in `src/templates/index.html`: OSRM レスポンスの legs[0].steps を走査。各 step の maneuver.location にマーカーを配置。マーカーをクリックするとポップアップで方向指示（maneuver.type + modifier）、道路名（name）、距離（distance）を表示
- [x] T025 [US3] Implement loading indicator in `src/templates/index.html`: ROUTING 状態時にローディングスピナーまたは「経路探索中...」メッセージを表示。経路探索完了またはエラー時に非表示
- [x] T026 [US3] Implement error handling in `src/templates/index.html`: OSRM 接続失敗時のエラーメッセージ表示（FR-009）。NoRoute/NoSegment レスポンス時の「ルートが見つかりません」メッセージ表示（FR-010）。エラー後に状態を ERROR に遷移し、次のクリックで復帰可能に
- [x] T027 [US3] Integrate routing trigger in `src/templates/index.html`: 終点マーカー配置直後に自動的に OSRM API 呼び出しを実行。状態を ROUTING → ROUTE_DISPLAYED に遷移。エラー時は ROUTING → ERROR に遷移
- [x] T028 [US3] Verify contract test passes with `uv run pytest tests/contract/test_osrm.py` (OSRM サーバー起動時)

**Checkpoint**: 始点・終点指定後にルート線、距離・所要時間、ターンバイターンポップアップが表示される。エラー時にメッセージが表示される

---

## Phase 6: User Story 4 - 繰り返しルート検索 (Priority: P2)

**Goal**: ルート表示完了後に新しいクリックで前回のルートをクリアし、新しい経路探索を開始できる

**Independent Test**: ルート表示後に地図を再度クリックし、前回のルートがクリアされて新しい始点が設定されることを確認

### Implementation for User Story 4

- [x] T029 [US4] Implement route clearing logic in `src/templates/index.html`: ROUTE_DISPLAYED または ERROR 状態でクリック時、既存のルート線レイヤー、マーカー（始点・終点・ステップ）、情報パネルをすべて地図から削除。状態を IDLE に戻し、クリック位置を新しい始点として設定
- [ ] T030 [US4] Manual verification: ルート表示 → 再クリック → 前回クリア → 新始点設定 → 新終点設定 → 新ルート表示の一連フローを10回以上繰り返し確認（SC-005）

**Checkpoint**: ルート表示完了後にクリックで前回のルートがクリアされ、連続10回以上の経路探索が問題なく動作する

---

## Phase 7: User Story 5 - 高速道路回避オプション (追加機能)

**Goal**: チェックボックスで高速道路を除外したルートを取得できる。ルート表示中にチェックを切り替えると自動でリルートされる

**Independent Test**: チェック ON/OFF の切り替えでルートが再描画され、始点・終点マーカーはそのまま保持されることを確認する

### Tests for User Story 5

- [x] T034 [P] [US5] E2E test T8 in `tests/e2e/test_route_flow.py`: `#avoid-highway` チェックボックスが初期状態で表示・未チェックであることを確認
- [x] T035 [P] [US5] E2E test T9 in `tests/e2e/test_route_flow.py`: チェック ON → 2点クリック → ルートが表示されることを確認
- [x] T036 [P] [US5] E2E test T10 in `tests/e2e/test_route_flow.py`: チェック ON ルート → リセット → チェック OFF ルート の連続フロー成功を確認
- [x] T037 [P] [US5] E2E test T11 in `tests/e2e/test_route_flow.py`: ルート表示中にチェックを切り替えると自動リルートされ、マーカーが保持されることを確認

### Implementation for User Story 5

- [x] T038 [US5] Add avoid-highway checkbox UI in `src/templates/index.html`: `#route-options` パネル（左上、`position: absolute; top: 10px; left: 10px`）に `<input type="checkbox" id="avoid-highway"> 高速道路を使わない` を配置。常時表示
- [x] T039 [US5] Add `exclude` parameter to OSRM API call in `src/templates/index.html`: `fetchRoute()` 内で `avoid-highway` チェック状態を読み取り、ON の場合 `&exclude=motorway` を URL に付与
- [x] T040 [US5] Implement `clearRouteOnly()` in `src/templates/index.html`: ルート線・ステップマーカー・情報パネルのみクリアし、始点・終点マーカーと座標は保持する関数
- [x] T041 [US5] Implement checkbox change listener in `src/templates/index.html`: `avoid-highway` の `change` イベントで、`ROUTE_DISPLAYED` または `ERROR` 状態なら `clearRouteOnly()` → `doRouting()` を呼び出して自動リルート
- [x] T042 [US5] Verify all E2E tests pass: `uv run pytest -m e2e -v` で 12 テスト全通過を確認

**Checkpoint**: チェック ON/OFF でルートが切り替わり、始点・終点マーカーは保持される。E2E 12 テスト全通過

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T043 [P] Verify Leaflet CDN の SRI ハッシュが正しいことを確認し、`src/templates/index.html` に crossorigin="anonymous" 属性を追加
- [x] T044 [P] Run quickstart.md validation: quickstart.md の手順に従い、クリーンな環境から起動→全機能動作を確認
- [x] T045 全テスト実行と最終確認: `uv run pytest` で全テストが通過することを確認

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **US1 (Phase 3)**: Depends on Foundational - 地図表示基盤
- **US2 (Phase 4)**: Depends on US1 - クリック操作に地図が必要
- **US3 (Phase 5)**: Depends on US2 - 経路探索に始点・終点が必要
- **US4 (Phase 6)**: Depends on US3 - クリア対象のルートが必要
- **US5 (Phase 7)**: Depends on US3 - OSRM API 呼び出しの拡張
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Depends on US1 (地図表示が必須)
- **User Story 3 (P1)**: Depends on US2 (始点・終点指定が必須)
- **User Story 4 (P2)**: Depends on US3 (ルート表示が必須)
- **User Story 5 (追加)**: Depends on US3 (fetchRoute の拡張)

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- State management before UI interaction
- Core logic before error handling
- Story complete before moving to next priority

### Parallel Opportunities

- T003 and T004 can run in parallel (Phase 1)
- T006, T007, T008 can run in parallel (Phase 2 tests)
- T020 can run in parallel with US2 implementation (Phase 5 test)
- T034, T035, T036, T037 can run in parallel (Phase 7 tests)
- T043 and T044 can run in parallel (Phase 8)

---

## Implementation Strategy

### MVP First (User Story 1 → 2 → 3)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: US1 - 地図表示
4. Complete Phase 4: US2 - 始点・終点指定
5. Complete Phase 5: US3 - 経路探索・ルート表示
6. **STOP and VALIDATE**: 基本的なルート表示が動作する MVP
7. Deploy/demo if ready

### Incremental Delivery

1. Setup + Foundational → FastAPI サーバー起動可能
2. US1 → 地図表示 MVP
3. US2 → マーカー配置が動作
4. US3 → 経路探索・全情報表示（完全な MVP!）
5. US4 → 連続利用が可能に
6. US5 → 高速道路回避・自動リルート
7. Polish → 品質・セキュリティ確認

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- US1→US2→US3 は順序依存あり（同一ファイル index.html への段階的追加）
- US4 は US3 完了後に独立して実装可能
- US5 は US3 完了後に独立して実装可能（fetchRoute の拡張）
- OSRM 契約テスト（T020）は OSRM サーバー起動時のみ実行される
- 手動検証タスク（T015, T019, T030）はブラウザでの目視確認
- Commit after each task or logical group
