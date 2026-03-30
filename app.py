"""
日記アプリ - Flaskサーバー
REST APIで日記のCRUD操作を提供する
"""
import logging
import sys
from flask import Flask, jsonify, request, render_template

import database

# Windows環境のエンコーディング対策
sys.stdout.reconfigure(encoding='utf-8')

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('app.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)


# --- ページ ---

@app.route("/")
def index() -> str:
    """メインページを表示する"""
    return render_template("index.html")


# --- REST API ---

@app.route("/api/entries", methods=["GET"])
def api_get_entries():
    """日記一覧を取得する（検索対応）

    クエリパラメータ:
        q: 検索キーワード（省略時は全件）
        limit: 取得件数（デフォルト50）
        offset: オフセット（デフォルト0）
    """
    try:
        keyword = request.args.get("q", "")
        if keyword:
            entries = database.search_entries(keyword)
        else:
            limit = request.args.get("limit", 50, type=int)
            offset = request.args.get("offset", 0, type=int)
            entries = database.get_entries(limit=limit, offset=offset)
        return jsonify(entries)
    except Exception as e:
        logger.error("API一覧取得エラー: %s", e)
        return jsonify({"error": "取得に失敗しました"}), 500


@app.route("/api/entries/<int:entry_id>", methods=["GET"])
def api_get_entry(entry_id: int):
    """日記エントリを1件取得する"""
    try:
        entry = database.get_entry(entry_id)
        if entry is None:
            return jsonify({"error": "見つかりません"}), 404
        return jsonify(entry)
    except Exception as e:
        logger.error("API取得エラー: %s", e)
        return jsonify({"error": "取得に失敗しました"}), 500


@app.route("/api/entries", methods=["POST"])
def api_create_entry():
    """日記エントリを作成する

    リクエストボディ（JSON）:
        date: 日付（YYYY-MM-DD）
        title: タイトル
        content: 本文
        mood: 気分（任意）
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "JSONが必要です"}), 400

        # バリデーション
        date = data.get("date", "")
        title = data.get("title", "").strip()
        content = data.get("content", "").strip()
        mood = data.get("mood", "")

        if not date or not title or not content:
            return jsonify({"error": "日付・タイトル・本文は必須です"}), 400

        entry_id = database.create_entry(date, title, content, mood)
        return jsonify({"id": entry_id, "message": "作成しました"}), 201
    except Exception as e:
        logger.error("API作成エラー: %s", e)
        return jsonify({"error": "作成に失敗しました"}), 500


@app.route("/api/entries/<int:entry_id>", methods=["PUT"])
def api_update_entry(entry_id: int):
    """日記エントリを更新する"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "JSONが必要です"}), 400

        date = data.get("date", "")
        title = data.get("title", "").strip()
        content = data.get("content", "").strip()
        mood = data.get("mood", "")

        if not date or not title or not content:
            return jsonify({"error": "日付・タイトル・本文は必須です"}), 400

        updated = database.update_entry(entry_id, date, title, content, mood)
        if not updated:
            return jsonify({"error": "見つかりません"}), 404
        return jsonify({"message": "更新しました"})
    except Exception as e:
        logger.error("API更新エラー: %s", e)
        return jsonify({"error": "更新に失敗しました"}), 500


@app.route("/api/entries/<int:entry_id>", methods=["DELETE"])
def api_delete_entry(entry_id: int):
    """日記エントリを削除する"""
    try:
        deleted = database.delete_entry(entry_id)
        if not deleted:
            return jsonify({"error": "見つかりません"}), 404
        return jsonify({"message": "削除しました"})
    except Exception as e:
        logger.error("API削除エラー: %s", e)
        return jsonify({"error": "削除に失敗しました"}), 500


if __name__ == "__main__":
    # DB初期化
    database.init_db()
    logger.info("日記アプリ起動: http://localhost:5000")
    # スマホからもアクセスできるよう 0.0.0.0 でバインド
    app.run(host="0.0.0.0", port=5000, debug=True)
