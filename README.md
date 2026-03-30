# Diary App

Python（Flask）+ SQLite で構築したシンプルな日記アプリ。スマホ対応のダークテーマUI。

## 機能

- 日記の作成・閲覧・編集・削除（REST API）
- キーワード検索
- 気分の絵文字セレクタ（10種類）
- JSONエクスポート
- モバイルレスポンシブ対応

## 技術スタック

- **バックエンド**: Python / Flask
- **データベース**: SQLite
- **フロントエンド**: HTML / CSS / JavaScript（フレームワークなし）

## セットアップ

```bash
pip install -r requirements.txt
python app.py
```

ブラウザで http://localhost:5000 を開く

## API エンドポイント

| メソッド | パス | 説明 |
|---------|------|------|
| GET | `/api/entries` | 一覧取得 |
| GET | `/api/entries?q=keyword` | 検索 |
| GET | `/api/entries/<id>` | 1件取得 |
| POST | `/api/entries` | 作成 |
| PUT | `/api/entries/<id>` | 更新 |
| DELETE | `/api/entries/<id>` | 削除 |
