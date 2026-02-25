# Tasks: マーカードラッグによる自動リルート

**Input**: Design documents from `/specs/003-draggable-markers/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Constitution 原則 III（Test-First）に基づき、テストタスクを含む。

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

## Path Conventions

- **Web app (Python backend + HTML/JS frontend)**:
  - Frontend: `src/templates/` (Jinja2)
  - Tests: `tests/` at repository root

---

## Phase 1: Setup

**Purpose**: 実装前のベースライン確認

- [x] T001 Verify existing E2E tests pass as baseline: `uv run pytest -m e2e -v`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: ドラッグ操作中の二重リクエスト防止（FR-006）。
両 User Story の dragend ハンドラから `doRouting()` が呼ばれるため、
この変更が共通基盤として必要。

- [x] T002 Modify `doRouting()` in `src/templates/index.html`: 関数冒頭で `originMarker?.dragging.disable()` と `destinationMarker?.dragging.disable()` を呼び、finally ブロックで両マーカーの `dragging.enable()` を呼んで、経路探索中はドラッグを無効化する

**Checkpoint**: `doRouting()` が探索中にドラッグを無効化し、完了後（成功・エラー問わず）再有効化する

---

## Phase 3: User Story 1 - マーカーのドラッグ移動とリルート (Priority: P1) 🎯 MVP

**Goal**: ルート表示中に始点・終点マーカーをドラッグ＆ドロップすると、新しい位置でリルートされる

**Independent Test**: ルートを表示した状態で始点マーカーをドラッグし、ドロップ後に新しいルートが表示されること。終点マーカーでも同様に動作すること

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T003 [US1] E2E test T18 in `tests/e2e/test_route_flow.py`: `test_drag_origin_marker_rereoutes` — ルート表示後に始点マーカーを `page.mouse` でドラッグ → ドロップ後に `#info-panel` が再表示され `km` が含まれる
- [x] T004 [US1] E2E test T19 in `tests/e2e/test_route_flow.py`: `test_drag_destination_marker_reroutes` — ルート表示後に終点マーカーをドラッグ → ドロップ後にリルート完了

### Implementation for User Story 1

- [x] T005 [US1] Add `draggable: true` to originMarker creation in `src/templates/index.html`: `L.marker(e.latlng, { icon: originIcon, draggable: true })` に変更
- [x] T006 [US1] Add `draggable: true` to destinationMarker creation in `src/templates/index.html`: `L.marker(e.latlng, { icon: destinationIcon, draggable: true })` に変更
- [x] T007 [US1] Add `onMarkerDragEnd()` function and `dragend` listeners in `src/templates/index.html`: `e.target.getLatLng()` で座標を更新し、`appState === ROUTE_DISPLAYED` または `ERROR` の場合は `clearRouteOnly()` → `doRouting()` を呼ぶ関数を定義。originMarker・destinationMarker 生成後に `marker.on("dragend", onMarkerDragEnd)` を追加
- [x] T008 [US1] Verify US1 E2E tests pass: `uv run pytest -m e2e -v -k "drag"`

**Checkpoint**: ルート表示中に始点・終点マーカーをドラッグ＆ドロップするとリルートが動作する

---

## Phase 4: User Story 2 - ルートなし状態でのマーカー移動 (Priority: P2)

**Goal**: 始点のみ設定済み（ルートなし）の状態で始点マーカーをドラッグしても、リルートは発生せず位置のみ更新される

**Independent Test**: 始点のみ設定した状態で始点マーカーをドラッグ移動し、info-panel が非表示のままであること。その後に終点をクリックすると新しい位置からルートが計算されること

### Tests for User Story 2

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T009 [US2] E2E test T20 in `tests/e2e/test_route_flow.py`: `test_drag_origin_marker_no_reroute_without_destination` — 始点のみ設定した状態で始点マーカーをドラッグ → `#info-panel` が表示されないこと・マーカーが新しい位置に移動していること

### Implementation for User Story 2

- [x] T010 [US2] Verify `onMarkerDragEnd()` in `src/templates/index.html` already handles `ORIGIN_SET` state correctly: `appState === ORIGIN_SET` のとき `originLatLng` を更新するのみでリルートしないことをコードレビューで確認（追加実装不要）
- [x] T011 [US2] Verify US2 E2E test passes: `uv run pytest -m e2e -v -k "drag"`

**Checkpoint**: 始点のみ状態でドラッグしてもリルートは発生せず、その後の終点クリックで正常にルーティングされる

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: 最終検証

- [x] T012 Run full test suite and final check: `uv run pytest -v` で全テストが通過することを確認
- [ ] T013 Validate quickstart.md scenarios: quickstart.md の5シナリオを実際のブラウザで手動確認

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: 依存なし — すぐ開始可能
- **Foundational (Phase 2)**: T001 完了後 — US1・US2 の両方をブロック
- **US1 (Phase 3)**: T002 完了後に開始可能
- **US2 (Phase 4)**: T007 完了後（`onMarkerDragEnd` 実装済みが前提）
- **Polish (Phase 5)**: US1・US2 完了後

### User Story Dependencies

- **User Story 1 (P1)**: Foundational（T002）完了後に開始
- **User Story 2 (P2)**: US1（T007）完了後 — `onMarkerDragEnd` の実装に依存

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- 同一ファイル（index.html）への変更は順序どおりに実行（T005 → T006 → T007）

### Parallel Opportunities

- T003・T004 は概念的に独立しているが同一ファイルのため順次実行
- T012・T013 は独立して実行可能（[P] で構わない）

---

## Parallel Example: User Story 1

```bash
# テストを先に書いてから実装:
T003 → T004 (テスト記述) → ensure they FAIL
T005 → T006 → T007 (実装) → T008 (検証)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001)
2. Complete Phase 2: Foundational (T002)
3. Complete Phase 3: US1（T003〜T008）
4. **STOP and VALIDATE**: 始点・終点ドラッグでリルートが動作することを確認
5. Demo/確認後に US2 へ

### Incremental Delivery

1. T001 + T002 → ベースライン確認 + 基盤整備
2. Phase 3 (US1) → ドラッグリルート基本動作（主要 MVP）
3. Phase 4 (US2) → ルートなし状態でのドラッグ対応（堅牢性向上）
4. Phase 5 → 品質確認

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- `onMarkerDragEnd` は US1 で実装し、US2 の ORIGIN_SET 対応は if 条件で自動的に処理される（追加実装不要）
- Playwright でのドラッグ操作は `page.locator(".leaflet-marker-icon").first().drag_to(target)` または `page.mouse.move/down/up` で実装する
- 契約テスト・バックエンドテストの変更は不要
