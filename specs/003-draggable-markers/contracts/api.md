# API Contracts: マーカードラッグによる自動リルート

## 新規エンドポイント

なし。このフィーチャーはすべてフロントエンド側の変更であり、
バックエンド API の追加・変更は不要。

---

## 再利用する既存エンドポイント

### OSRM Route API（変更なし）

ドラッグリルートは既存の `fetchRoute()` を呼ぶだけで対応できる。
API 呼び出しのパラメータに変更はない。

```
GET {modeBaseUrls[selectedMode]}/{originLng},{originLat};{destLng},{destLat}
    ?steps=true&geometries=geojson&overview=full[&exclude=motorway]
```

**呼び出し元の変化**:
- 従来: 地図クリック（2回目）
- 追加: マーカーの `dragend` イベント（ドロップ完了時）

**座標の取得元**:
- 従来: `e.latlng`（map click イベント）
- 追加: `e.target.getLatLng()`（marker dragend イベント）

---

## FastAPI エンドポイント（変更なし）

| エンドポイント | 変更 |
|--------------|------|
| `GET /` | なし |
| `GET /config` | なし |

---

## 変更サマリー

このフィーチャーで変更・追加が必要なファイルは以下のみ:

| ファイル | 変更種別 | 内容 |
|---------|---------|------|
| `src/templates/index.html` | 修正 | マーカーに `draggable: true`、`dragend` ハンドラ追加 |
| `tests/e2e/test_route_flow.py` | 修正 | E2E テスト追加 |
