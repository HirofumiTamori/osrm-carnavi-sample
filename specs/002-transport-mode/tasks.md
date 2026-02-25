# Tasks: 走行モード選択（自動車・自転車・徒歩）

**Input**: Design documents from `/specs/002-transport-mode/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Constitution 原則 III（Test-First）に基づき、テストタスクを含む。

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

## Path Conventions

- **Web app (Python backend + HTML/JS frontend)**:
  - Backend: `src/` at repository root
  - Frontend: `src/templates/` (Jinja2)
  - Tests: `tests/` at repository root
  - Config: `config.json` at repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: 設定ファイルに走行モード別ポートを追加する

- [x] T001 Update `config.json`: `car_port: 5000`, `bike_port: 5001`, `walk_port: 5002` を追加（`osrm_host` は維持）

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: バックエンドの設定読み込みとテンプレート注入を走行モード対応に拡張する。
フロントエンド実装のすべてはこのフェーズ完了後に開始する。

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Tests for Foundation

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T002 [P] Update `tests/test_config.py`: `car_base_url`・`bike_base_url`・`walk_base_url` の導出テストを追加（例: `http://localhost:5001/route/v1/cycling`）
- [x] T003 [P] Update `tests/test_main.py`: GET / テンプレート注入に `car_base_url`・`bike_base_url`・`walk_base_url` が含まれることを確認するテストを追加。GET /config レスポンスに3つの URL が含まれることを確認するテストを追加

### Implementation for Foundation

- [x] T004 Update `src/config.py`: `AppConfig` に `car_port`・`bike_port`・`walk_port` フィールドを追加。`car_base_url`・`bike_base_url`・`walk_base_url` を導出するロジックを実装（パス: `/route/v1/driving`・`/route/v1/cycling`・`/route/v1/foot`）。既存の `osrm_base_url` を `car_base_url` に置き換え
- [x] T005 Update `src/main.py`: GET / エンドポイントで `car_base_url`・`bike_base_url`・`walk_base_url` をテンプレートに注入。GET /config エンドポイントのレスポンスを3つの URL に更新。`osrm_base_url` の参照を `car_base_url` に置き換え
- [x] T006 Verify foundation tests pass: `uv run pytest tests/test_config.py tests/test_main.py`

**Checkpoint**: FastAPI サーバーが3モード分の URL を設定から読み込み、テンプレートと /config へ正しく注入できる

---

## Phase 3: User Story 1 - 走行モードの選択と経路探索 (Priority: P1) 🎯 MVP

**Goal**: 地図上部のラジオボタンで走行モードを選択し、選択したモードで経路探索できる。モードはリセット後も保持される

**Independent Test**: ラジオボタンで「自転車」を選択し、始点・終点を指定して自転車ルートが表示されること。さらにリセット後に再度指定しても「自転車」のままであることを確認する

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T007 [P] [US1] E2E test in `tests/e2e/test_route_flow.py` — T12: ラジオボタンの初期状態（3つのラジオボタンが表示され、「自動車」が選択済み）
- [x] T008 [P] [US1] E2E test in `tests/e2e/test_route_flow.py` — T13: 自転車モードを選択して2点クリック → ルートが表示される
- [x] T009 [P] [US1] E2E test in `tests/e2e/test_route_flow.py` — T14: 自転車モード選択後にルート→リセット→再ルートしてもモードが「自転車」のまま保持される

### Implementation for User Story 1

- [x] T010 [US1] Add radio button panel CSS in `src/templates/index.html`: `#transport-mode` パネル（`position: absolute; top: 10px; left: 50%; transform: translateX(-50%)`）を `#info-panel` と同スタイルで追加
- [x] T011 [US1] Add radio button HTML in `src/templates/index.html`: `#transport-mode` div 内に `car`・`bike`・`foot` の3つの radio input（name="transport-mode"）と「自動車」「自転車」「徒歩」ラベルを追加。デフォルト選択は `car`
- [x] T012 [US1] Add `modeBaseUrls` JS constant and `selectedMode` state in `src/templates/index.html`: Jinja2 変数から `{ car: "{{ car_base_url }}", bike: "{{ bike_base_url }}", walk: "{{ walk_base_url }}" }` を構築。`selectedMode` 変数（初期値 `"car"`）を追加。`OSRM_BASE_URL` 定数を削除
- [x] T013 [US1] Update `fetchRoute()` in `src/templates/index.html`: URL 構築を `OSRM_BASE_URL` から `modeBaseUrls[selectedMode]` に変更
- [x] T014 [US1] Verify US1 E2E tests pass: `uv run pytest -m e2e -v -k "transport or mode"`

**Checkpoint**: ラジオボタンで走行モードを選択して経路探索でき、モードがリセット後も保持される

---

## Phase 4: User Story 2 - 走行モード切り替えによる自動リルート (Priority: P1)

**Goal**: ルート表示中にラジオボタンを切り替えると、始点・終点マーカーを保持したまま新しいモードで自動的にリルートされる。経路探索中の切り替えは無視される

**Independent Test**: 自動車でルート表示後にラジオボタンを「徒歩」に変更し、マーカーが保持されたまま徒歩ルートが再表示されることを確認する

### Tests for User Story 2

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T015 [P] [US2] E2E test in `tests/e2e/test_route_flow.py` — T15: ルート表示中にラジオボタンを切り替えると自動リルートされ、始点・終点マーカーが保持される
- [x] T016 [P] [US2] E2E test in `tests/e2e/test_route_flow.py` — T16: 3モードすべてを順番に切り替えて、それぞれルートが表示される

### Implementation for User Story 2

- [x] T017 [US2] Add radio button change listener in `src/templates/index.html`: `transport-mode` ラジオボタンの `change` イベントで `selectedMode` を更新。`ROUTE_DISPLAYED` または `ERROR` 状態であれば `clearRouteOnly()` → `doRouting()` を呼び出す。`ROUTING` 状態では `selectedMode` の更新のみ行い、リルートはしない
- [x] T018 [US2] Verify US2 E2E tests pass: `uv run pytest -m e2e -v`

**Checkpoint**: ラジオボタン切り替えで自動リルートされ、始点・終点マーカーが保持される。探索中の切り替えは無視される

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: 契約テスト拡張・最終検証

- [x] T019 [P] Add cycling contract test in `tests/contract/test_osrm.py`: 自転車 OSRM（ポート5001）への疎通確認と `/route/v1/cycling` レスポンススキーマ検証。`pytest.mark.skipif` で未起動時はスキップ
- [x] T020 [P] Add foot contract test in `tests/contract/test_osrm.py`: 徒歩 OSRM（ポート5002）への疎通確認と `/route/v1/foot` レスポンススキーマ検証。`pytest.mark.skipif` で未起動時はスキップ
- [x] T021 Run quickstart.md validation: 3サーバー起動環境で全走行モード動作を確認済み（自転車・徒歩サーバー起動後にE2E全テストパス）
- [x] T022 Run all tests and final check: `uv run pytest -v` で全テストが通過することを確認
- [x] T023 Fix `modeBaseUrls` key mismatch in `src/templates/index.html`: `"walk"` キーを `"foot"` に修正（ラジオボタン value="foot" と不一致だったバグ）
- [x] T024 [US1] Grayout avoid-highway checkbox for non-car modes in `src/templates/index.html`: `updateAvoidHighwayState(mode)` 関数を追加し、自転車・徒歩モード選択時に `#avoid-highway` を `disabled` にしてラベルに `.disabled` クラスを付与。E2E テスト T17 を追加（FR-008 対応）

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on T001 (config.json) — BLOCKS all user stories
- **US1 (Phase 3)**: Depends on Foundational complete (T006 passed)
- **US2 (Phase 4)**: Depends on US1 complete — `clearRouteOnly()` と `modeBaseUrls` が必要
- **Polish (Phase 5)**: Depends on both user stories complete

### User Story Dependencies

- **User Story 1 (P1)**: Foundational 完了後に開始可能
- **User Story 2 (P1)**: US1 完了後に開始（`selectedMode` と `modeBaseUrls` に依存）

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- CSS/HTML before JavaScript state
- State management before event handlers
- Core implementation before integration

### Parallel Opportunities

- T002 and T003 can run in parallel (Phase 2 tests — different test files)
- T007, T008, T009 can run in parallel (Phase 3 E2E tests)
- T015, T016 can run in parallel (Phase 4 E2E tests)
- T019, T020 can run in parallel (Phase 5 contract tests)

---

## Parallel Example: User Story 1

```bash
# E2E テスト3件を並行作成:
Task: "T12: radio button initial state test"
Task: "T13: bike mode routing test"
Task: "T14: mode persistence test"

# 実装は順番に:
T010 → T011 → T012 → T013 → T014(verify)
```

---

## Implementation Strategy

### MVP First (User Story 1 → 2)

1. Complete Phase 1: Setup (T001)
2. Complete Phase 2: Foundational (T002–T006)
3. Complete Phase 3: US1 — ラジオボタン選択とモード別ルーティング
4. **STOP and VALIDATE**: 3モードで経路探索できることを確認
5. Complete Phase 4: US2 — 自動リルート
6. Complete Phase 5: Polish

### Incremental Delivery

1. T001 + Phase 2 → バックエンドが3モード URL を提供
2. Phase 3 → モード選択でルーティング動作（独立して価値あり）
3. Phase 4 → モード切り替えで自動リルート（利便性向上）
4. Phase 5 → 品質・契約テスト

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- `OSRM_BASE_URL` 定数は `modeBaseUrls[selectedMode]` に完全置き換え（T012, T013）
- `avoid-highway` の `exclude=motorway` は自動車モードのみ有効。自転車・徒歩に付与した場合の動作は OSRM サーバー依存（仕様上は自動車モード時のみ付与する変更が望ましい）
- 契約テスト（T019, T020）は各 OSRM サーバー起動時のみ実行される
- Commit after each task or logical group
