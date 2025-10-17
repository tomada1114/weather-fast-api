# Repository Guidelines

## Project Structure & Module Organization
- `app/` は FastAPI 実装の中心です。`main.py` がアプリのエントリーポイント、`routers/` がエンドポイント定義、`services/` が OpenWeatherMap 連携、`schemas/` が Pydantic モデル、`config.py` が設定ローダーです。
- `tests/` は pytest ベースのユニットテストを配置し、`conftest.py` で共通フィクスチャとモック設定を行います。
- ドキュメント類はルートに集約 (`requirements.md`, `design.md`, `task.md`, `README.md`) されているため、実装前に参照してください。

## Build, Test, and Development Commands
- `python3 -m venv myvenv && source myvenv/bin/activate` — 仮想環境の作成と有効化。
- `pip install -r requirements.txt` — 依存関係のインストール。新規ライブラリは必ずファイルに追記してから実行します。
- `uvicorn app.main:app --reload` — ホットリロード付きでローカルサーバーを起動。
- `pytest` — すべてのユニットテストを実行し、外部 API をモックした状態で検証します。

## Coding Style & Naming Conventions
- PEP 8 に準拠し、4 スペースインデントと snake_case の変数・関数名、CamelCase の Pydantic モデル名を徹底します。
- ルーターは機能単位で `app/routers` に分割し、サービス層のメソッドは `fetch_...` などの動詞で開始します。
- 将来的に `ruff` や `black` を導入する場合でも、まずは `design.md` の指針に従ってください。

## Testing Guidelines
- テストは pytest + `httpx.MockTransport` を用いて外部通信を再現しない構成にします。
- テスト名は `test_<feature>_<scenario>` 形式で、成功・バリデーションエラー・外部 API エラーの各経路を網羅してください。
- テスト追加時は `pytest` をローカルで実行し、失敗時はログを添えて修正します。

## Commit & Pull Request Guidelines
- コミットメッセージは Conventional Commits（例: `feat: add forecast endpoint`, `fix: handle invalid city`）を採用します。
- PR では関連 Step (`task.md`) を参照し、概要・テスト結果 (`pytest` の出力や手動確認)・影響範囲を記載します。必要に応じてスクリーンショットや API レスポンス例を添付してください。

## Security & Configuration Tips
- API キーなどの秘密情報は `.env` に格納し、`app/config.py` の Pydantic Settings から読み込みます。
- httpx クライアントはタイムアウト設定済みですが、機能追加時はレート制限やリトライ戦略を忘れずに検討してください。
