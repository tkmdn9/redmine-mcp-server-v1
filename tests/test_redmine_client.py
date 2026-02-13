"""Redmine APIクライアントのテスト."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from src.redmine_client import (
    RedmineClient,
    RedmineClientError,
    RedmineAuthenticationError,
    RedmineNotFoundError,
)


@pytest.fixture
def redmine_client():
    """テスト用のRedmineClientインスタンスを作成."""
    with patch.dict("os.environ", {
        "REDMINE_BASE_URL": "https://test.redmine.com",
        "REDMINE_API_KEY": "test-api-key"
    }):
        return RedmineClient()


def create_mock_response(status_code: int, json_data: dict):
    """モックレスポンスを作成するヘルパー関数."""
    mock_resp = MagicMock()
    mock_resp.status_code = status_code
    mock_resp.json.return_value = json_data
    mock_resp.raise_for_status = MagicMock()
    mock_resp.text = str(json_data)
    return mock_resp


@pytest.mark.asyncio
class TestRedmineClient:
    """RedmineClientのテストクラス."""

    async def test_init_with_env_vars(self):
        """環境変数からの初期化テスト."""
        with patch.dict("os.environ", {
            "REDMINE_BASE_URL": "https://example.com",
            "REDMINE_API_KEY": "my-key"
        }):
            client = RedmineClient()
            assert client.base_url == "https://example.com"
            assert client.api_key == "my-key"

    async def test_init_with_params(self):
        """パラメータからの初期化テスト."""
        client = RedmineClient(
            base_url="https://custom.com",
            api_key="custom-key"
        )
        assert client.base_url == "https://custom.com"
        assert client.api_key == "custom-key"

    async def test_init_without_url_raises_error(self):
        """URLなしで初期化するとエラー."""
        with patch.dict("os.environ", {}, clear=True):
            with pytest.raises(RedmineClientError, match="REDMINE_BASE_URLが設定されていません"):
                RedmineClient()

    async def test_get_issue_success(self, redmine_client):
        """チケット取得の成功テスト."""
        mock_response = {
            "issue": {
                "id": 123,
                "subject": "テストチケット",
                "description": "テスト説明"
            }
        }

        mock_resp = create_mock_response(200, mock_response)
        
        with patch("httpx.AsyncClient.request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_resp

            result = await redmine_client.get_issue(123)

            assert result == mock_response
            assert result["issue"]["id"] == 123
            assert result["issue"]["subject"] == "テストチケット"

    async def test_get_issue_with_include(self, redmine_client):
        """includeパラメータ付きチケット取得."""
        mock_resp = create_mock_response(200, {"issue": {}})
        
        with patch("httpx.AsyncClient.request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_resp

            await redmine_client.get_issue(123, include=["journals", "attachments"])

            # パラメータが正しく渡されているか確認
            call_kwargs = mock_request.call_args.kwargs
            assert "params" in call_kwargs
            assert call_kwargs["params"]["include"] == "journals,attachments"

    async def test_get_issue_not_found(self, redmine_client):
        """存在しないチケットの取得."""
        mock_resp = create_mock_response(404, {})
        
        with patch("httpx.AsyncClient.request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_resp

            with pytest.raises(RedmineNotFoundError):
                await redmine_client.get_issue(999)

    async def test_authentication_error(self, redmine_client):
        """認証エラーのテスト."""
        mock_resp = create_mock_response(401, {})
        
        with patch("httpx.AsyncClient.request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_resp

            with pytest.raises(RedmineAuthenticationError, match="認証に失敗しました"):
                await redmine_client.get_issue(123)

    async def test_search_issues(self, redmine_client):
        """チケット検索のテスト."""
        mock_response = {
            "issues": [
                {"id": 1, "subject": "バグ1"},
                {"id": 2, "subject": "バグ2"},
            ],
            "total_count": 2
        }

        mock_resp = create_mock_response(200, mock_response)
        
        with patch("httpx.AsyncClient.request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_resp

            result = await redmine_client.search_issues(
                project_id=1,
                status_id="open",
                limit=10
            )

            assert result == mock_response
            assert len(result["issues"]) == 2

            # パラメータ確認
            call_kwargs = mock_request.call_args.kwargs
            params = call_kwargs["params"]
            assert params["project_id"] == 1
            assert params["status_id"] == "open"
            assert params["limit"] == 10

    async def test_create_issue(self, redmine_client):
        """チケット作成のテスト."""
        mock_response = {
            "issue": {
                "id": 456,
                "subject": "新しいチケット",
                "description": "詳細"
            }
        }

        mock_resp = create_mock_response(201, mock_response)
        
        with patch("httpx.AsyncClient.request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_resp

            result = await redmine_client.create_issue(
                project_id=1,
                subject="新しいチケット",
                description="詳細"
            )

            assert result["issue"]["id"] == 456
            assert result["issue"]["subject"] == "新しいチケット"

            # POSTリクエストの確認
            assert mock_request.call_args.kwargs["method"] == "POST"
            json_data = mock_request.call_args.kwargs["json"]
            assert json_data["issue"]["project_id"] == 1
            assert json_data["issue"]["subject"] == "新しいチケット"

    async def test_update_issue(self, redmine_client):
        """チケット更新のテスト."""
        mock_resp = create_mock_response(204, {})
        
        with patch("httpx.AsyncClient.request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_resp

            await redmine_client.update_issue(
                issue_id=123,
                notes="更新コメント",
                status_id=5
            )

            # PUTリクエストの確認
            assert mock_request.call_args.kwargs["method"] == "PUT"
            json_data = mock_request.call_args.kwargs["json"]
            assert json_data["issue"]["notes"] == "更新コメント"
            assert json_data["issue"]["status_id"] == 5

    async def test_get_projects(self, redmine_client):
        """プロジェクト一覧取得のテスト."""
        mock_response = {
            "projects": [
                {"id": 1, "name": "プロジェクトA"},
                {"id": 2, "name": "プロジェクトB"},
            ]
        }

        mock_resp = create_mock_response(200, mock_response)
        
        with patch("httpx.AsyncClient.request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_resp

            result = await redmine_client.get_projects()

            assert len(result["projects"]) == 2
            assert result["projects"][0]["name"] == "プロジェクトA"

    async def test_timeout_error(self, redmine_client):
        """タイムアウトエラーのテスト."""
        import httpx

        with patch("httpx.AsyncClient.request", new_callable=AsyncMock) as mock_request:
            mock_request.side_effect = httpx.TimeoutException("Timeout")

            with pytest.raises(RedmineClientError, match="タイムアウトしました"):
                await redmine_client.get_issue(123)
