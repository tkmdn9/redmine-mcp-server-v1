"""Redmine REST APIクライアント実装."""

import os
from typing import Any, Optional
import httpx
from dotenv import load_dotenv

# 環境変数の読み込み
load_dotenv()


class RedmineClientError(Exception):
    """Redmineクライアントのエラー基底クラス."""
    pass


class RedmineAuthenticationError(RedmineClientError):
    """認証エラー."""
    pass


class RedmineNotFoundError(RedmineClientError):
    """リソースが見つからないエラー."""
    pass


class RedmineClient:
    """Redmine REST APIクライアント."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: float = 30.0,
    ):
        """
        RedmineClientの初期化.

        Args:
            base_url: RedmineのベースURL（環境変数から取得可能）
            api_key: Redmine API Key（環境変数から取得可能）
            timeout: HTTPリクエストのタイムアウト秒数
        """
        # 環境変数から取得（引数が指定されていない場合）
        if base_url is None:
            base_url = os.getenv("REDMINE_BASE_URL", "")
        if api_key is None:
            api_key = os.getenv("REDMINE_API_KEY", "")
        
        self.base_url = base_url.rstrip("/") if base_url else ""
        self.api_key = api_key or ""

        if not self.base_url:
            raise RedmineClientError("REDMINE_BASE_URLが設定されていません")
        if not self.api_key:
            raise RedmineClientError("REDMINE_API_KEYが設定されていません")

        self.timeout = timeout
        self._headers = {
            "X-Redmine-API-Key": self.api_key,
            "Content-Type": "application/json",
        }

    async def _request(
        self,
        method: str,
        path: str,
        params: Optional[dict[str, Any]] = None,
        json_data: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """
        HTTPリクエストを実行する内部メソッド.

        Args:
            method: HTTPメソッド（GET, POST, PUT, DELETE）
            path: APIパス（例: /issues/123.json）
            params: クエリパラメータ
            json_data: JSONボディ

        Returns:
            APIレスポンスのJSON

        Raises:
            RedmineAuthenticationError: 認証エラー
            RedmineNotFoundError: リソースが見つからない
            RedmineClientError: その他のエラー
        """
        url = f"{self.base_url}{path}"

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.request(
                    method=method,
                    url=url,
                    headers=self._headers,
                    params=params,
                    json=json_data,
                )

                # ステータスコードに応じたエラーハンドリング
                if response.status_code == 401:
                    raise RedmineAuthenticationError("認証に失敗しました。API Keyを確認してください。")
                elif response.status_code == 404:
                    raise RedmineNotFoundError(f"リソースが見つかりません: {path}")
                elif response.status_code >= 400:
                    raise RedmineClientError(
                        f"APIエラー: {response.status_code} - {response.text}"
                    )

                response.raise_for_status()
                return response.json()

            except httpx.TimeoutException:
                raise RedmineClientError(f"リクエストがタイムアウトしました: {url}")
            except httpx.RequestError as e:
                raise RedmineClientError(f"リクエストエラー: {str(e)}")

    async def get_issue(self, issue_id: int, include: Optional[list[str]] = None) -> dict[str, Any]:
        """
        チケット1件を取得する.

        Args:
            issue_id: チケットID
            include: 含める関連情報（例: ["journals", "attachments"]）

        Returns:
            チケット情報を含む辞書

        Example:
            >>> client = RedmineClient()
            >>> issue = await client.get_issue(123)
            >>> print(issue["issue"]["subject"])
        """
        params = {}
        if include:
            params["include"] = ",".join(include)

        return await self._request("GET", f"/issues/{issue_id}.json", params=params)

    async def search_issues(
        self,
        project_id: Optional[int] = None,
        status_id: Optional[str] = None,
        assigned_to_id: Optional[int] = None,
        query: Optional[str] = None,
        limit: int = 25,
        offset: int = 0,
    ) -> dict[str, Any]:
        """
        チケットを検索する.

        Args:
            project_id: プロジェクトID
            status_id: ステータスID（"open", "closed", "*"など）
            assigned_to_id: 担当者ID
            query: 検索クエリ（subject/descriptionを検索）
            limit: 取得件数上限
            offset: オフセット

        Returns:
            チケット一覧を含む辞書

        Example:
            >>> issues = await client.search_issues(project_id=1, status_id="open", limit=10)
            >>> for issue in issues["issues"]:
            ...     print(issue["subject"])
        """
        params: dict[str, Any] = {
            "limit": limit,
            "offset": offset,
        }

        if project_id is not None:
            params["project_id"] = project_id
        if status_id is not None:
            params["status_id"] = status_id
        if assigned_to_id is not None:
            params["assigned_to_id"] = assigned_to_id
        if query:
            params["q"] = query

        return await self._request("GET", "/issues.json", params=params)

    async def create_issue(
        self,
        project_id: int,
        subject: str,
        description: str = "",
        tracker_id: int = 1,
        priority_id: int = 2,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """
        チケットを作成する.

        Args:
            project_id: プロジェクトID
            subject: 件名
            description: 説明
            tracker_id: トラッカーID（デフォルト: 1）
            priority_id: 優先度ID（デフォルト: 2=通常）
            **kwargs: その他のフィールド（assigned_to_id, category_id等）

        Returns:
            作成されたチケット情報

        Example:
            >>> issue = await client.create_issue(
            ...     project_id=1,
            ...     subject="新しいバグ",
            ...     description="詳細な説明",
            ...     assigned_to_id=5
            ... )
        """
        payload = {
            "issue": {
                "project_id": project_id,
                "subject": subject,
                "description": description,
                "tracker_id": tracker_id,
                "priority_id": priority_id,
                **kwargs,
            }
        }

        return await self._request("POST", "/issues.json", json_data=payload)

    async def update_issue(
        self,
        issue_id: int,
        notes: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        """
        チケットを更新する.

        Args:
            issue_id: チケットID
            notes: 更新コメント
            **kwargs: 更新するフィールド（subject, description, status_id等）

        Example:
            >>> await client.update_issue(
            ...     issue_id=123,
            ...     notes="修正完了",
            ...     status_id=5  # 終了
            ... )
        """
        payload: dict[str, Any] = {"issue": {**kwargs}}

        if notes:
            payload["issue"]["notes"] = notes

        await self._request("PUT", f"/issues/{issue_id}.json", json_data=payload)

    async def get_projects(self, limit: int = 100) -> dict[str, Any]:
        """
        プロジェクト一覧を取得する.

        Args:
            limit: 取得件数上限

        Returns:
            プロジェクト一覧
        """
        params = {"limit": limit}
        return await self._request("GET", "/projects.json", params=params)

    async def get_project(self, project_id: int) -> dict[str, Any]:
        """
        プロジェクト情報を取得する.

        Args:
            project_id: プロジェクトID

        Returns:
            プロジェクト情報
        """
        return await self._request("GET", f"/projects/{project_id}.json")
