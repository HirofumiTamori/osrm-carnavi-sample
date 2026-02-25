<!--
Sync Impact Report
- Version change: N/A -> 1.0.0
- Added principles:
  - I. Routing Accuracy First
  - II. Performance & Responsiveness
  - III. Test-First
  - IV. Simplicity & Sample Quality
  - V. OSRM Integration Integrity
- Added sections:
  - Technology Constraints
  - Development Workflow
  - Governance
- Templates requiring updates:
  - .specify/templates/plan-template.md: ✅ compatible (no changes needed)
  - .specify/templates/spec-template.md: ✅ compatible (no changes needed)
  - .specify/templates/tasks-template.md: ✅ compatible (no changes needed)
- Follow-up TODOs: none
-->

# OSRM CarNavi Sample Constitution

## Core Principles

### I. Routing Accuracy First

ルーティング結果の正確性はすべてに優先する。

- 経路探索結果は OSRM バックエンドの応答を忠実に反映しなければならない（MUST）
- 座標変換・投影処理において精度を損なう丸め処理を行ってはならない（MUST NOT）
- ルート表示と実際の道路ネットワークの乖離が発生した場合、
  ユーザーに明示的に通知しなければならない（MUST）
- 経路案内の方向指示（ターンバイターン）は OSRM の steps 応答に
  基づかなければならない（MUST）

**根拠**: カーナビの最も基本的な価値はドライバーを正しい目的地に
導くことであり、不正確な経路は安全上のリスクに直結する。

### II. Performance & Responsiveness

ナビゲーション体験はリアルタイム性が求められる。

- 経路探索リクエストの応答時間は 3 秒以内でなければならない（MUST）
- 地図タイルの描画は操作に対して 60fps を目標とする（SHOULD）
- OSRM API への通信失敗時は、最後に取得した有効な経路を
  保持し表示しなければならない（MUST）
- 大量のウェイポイントを扱う場合でも UI がブロックされては
  ならない（MUST NOT）

**根拠**: 運転中のナビゲーションは即時性が不可欠であり、
遅延やフリーズはユーザー体験と安全性を著しく損なう。

### III. Test-First

テスト駆動開発を基本とする。

- 新機能の実装前にテストを記述しなければならない（MUST）
- OSRM API との通信部分はモック/スタブを用いた単体テストを
  備えなければならない（MUST）
- 経路計算ロジックは既知の座標ペアによる回帰テストを
  含まなければならない（MUST）
- テストカバレッジの目標はビジネスロジック部分で 80% 以上と
  する（SHOULD）

**根拠**: ナビゲーションロジックの誤りは検出が困難であり、
自動テストによる継続的な品質保証が不可欠である。

### IV. Simplicity & Sample Quality

サンプルプロジェクトとしての明瞭さを維持する。

- コードは学習・参考目的で読みやすくなければならない（MUST）
- 過度な抽象化や将来の要件を見越した設計を行ってはならない
  （MUST NOT）
- 各モジュールの責務は単一かつ明確でなければならない（MUST）
- 外部依存は必要最小限に留めなければならない（MUST）
- コメントは「なぜ」を説明し、「何を」はコード自体で
  表現しなければならない（MUST）

**根拠**: サンプルプロジェクトの価値は、他の開発者が OSRM を
用いたカーナビ実装を理解・再現できることにある。

### V. OSRM Integration Integrity

OSRM バックエンドとの統合を正しく維持する。

- OSRM API のバージョンと互換性を明示的に文書化しなければ
  ならない（MUST）
- API レスポンスのスキーマ変更を検出する契約テストを
  備えなければならない（MUST）
- OSRM サーバーの接続設定は環境変数で外部化しなければ
  ならない（MUST）
- 地図データ（OSM）の更新手順を文書化しなければならない（MUST）

**根拠**: OSRM はプロジェクトの中核的外部依存であり、
統合の破綻はシステム全体の機能停止を意味する。

## Technology Constraints

- OSRM バックエンドは Docker コンテナとして提供し、
  ローカル開発環境の再現性を保証しなければならない（MUST）
- 地図表示ライブラリの選定は OSS ライセンスに準拠した
  ものに限定しなければならない（MUST）
- API 通信は HTTPS を使用しなければならない（MUST）
- 機密情報（API キー等）をソースコードに含めてはならない
  （MUST NOT）

## Development Workflow

- 機能追加・修正はフィーチャーブランチで行い、
  main ブランチへの直接コミットは禁止する（MUST NOT）
- プルリクエストにはレビュー承認を必須とする（MUST）
- コミットメッセージは Conventional Commits 形式に
  従わなければならない（MUST）
- CI パイプラインで全テストが通過しなければマージ
  してはならない（MUST NOT）

## Governance

この憲法はプロジェクトのすべての開発活動に優先する。

- 憲法の改正には改正内容の文書化、レビュー承認、
  および移行計画を必要とする（MUST）
- バージョン管理はセマンティックバージョニングに従う:
  - MAJOR: 原則の削除または根本的な再定義
  - MINOR: 新しい原則やセクションの追加・大幅な拡張
  - PATCH: 文言の修正、誤字修正、意味を変えない改善
- すべてのプルリクエストは本憲法への準拠を確認しなければ
  ならない（MUST）
- 複雑さの導入には正当な理由の文書化を必要とする（MUST）

**Version**: 1.0.0 | **Ratified**: 2026-02-18 | **Last Amended**: 2026-02-18
