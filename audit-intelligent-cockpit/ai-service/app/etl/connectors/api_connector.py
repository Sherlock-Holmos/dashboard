"""REST API 连接器 — 从外部 REST/HTTP API 提取数据。"""

from __future__ import annotations

import logging
import time
from typing import Any

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from ..context import PipelineContext
from ..exceptions import ConnectorError, RetryableError
from .base import BaseConnector

logger = logging.getLogger("etl.connector.api")


class APIConnector(BaseConnector):
    """
    REST API 连接器。

    配置 (config)::

        {
            "base_url": "https://api.example.com",
            "headers": {"Authorization": "Bearer xxx"},
            "timeout": 30,
            "verify_ssl": true,
            "max_retries": 3,
            "retry_backoff": 0.5,
        }

    阶段配置 (stage_config)::

        {
            "endpoint": "/v1/audit-data",
            "method": "GET",                    # GET | POST
            "params": {"page": 1, "size": 100}, # URL 查询参数
            "body": {},                          # POST body
            "data_path": "data.items",           # JSON 响应中数据所在路径
            "pagination": {                      # 可选分页配置
                "type": "offset",                # offset | cursor | page
                "page_param": "page",
                "size_param": "size",
                "page_size": 100,
                "max_pages": 50,
                "total_path": "data.total",
            },
            "dataframe_key": "main",
        }
    """

    connector_type = "api"

    def __init__(self, config: dict[str, Any]):
        super().__init__(config)
        self._session: requests.Session | None = None

    def connect(self) -> None:
        self._session = requests.Session()

        # 设置默认 Headers
        headers = self.config.get("headers", {})
        headers.setdefault("Accept", "application/json")
        headers.setdefault("User-Agent", "AuditETL/1.0")
        self._session.headers.update(headers)

        # 重试策略
        max_retries = self.config.get("max_retries", 3)
        backoff = self.config.get("retry_backoff", 0.5)
        retry = Retry(
            total=max_retries,
            backoff_factor=backoff,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST"],
        )
        adapter = HTTPAdapter(max_retries=retry)
        self._session.mount("http://", adapter)
        self._session.mount("https://", adapter)

        # SSL 验证
        self._session.verify = self.config.get("verify_ssl", True)

        self._connected = True
        logger.info("API 连接器就绪: base_url=%s", self.config.get("base_url", ""))

    def extract(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        if not self._session:
            self.connect()

        base_url = self.config.get("base_url", "").rstrip("/")
        endpoint = stage_config.get("endpoint", "")
        url = f"{base_url}{endpoint}" if base_url else endpoint

        if not url:
            raise ConnectorError("API URL 未配置", source="api")

        method = stage_config.get("method", "GET").upper()
        params = stage_config.get("params", {})
        body = stage_config.get("body", None)
        data_path = stage_config.get("data_path", "")
        timeout = self.config.get("timeout", 30)
        df_key = stage_config.get("dataframe_key", "main")
        pagination = stage_config.get("pagination", None)

        try:
            if pagination:
                records = self._paginated_fetch(url, method, params, body, data_path, timeout, pagination)
            else:
                records = self._single_fetch(url, method, params, body, data_path, timeout)

            df = pd.DataFrame(records) if records else pd.DataFrame()
            ctx.set_dataframe(df, df_key)
            ctx.use_dataframe(df_key)
            ctx.add_lineage(source=f"api:{url}", target=df_key, columns=list(df.columns))
            logger.info("API 提取完成: %d 条记录", len(df))
            return ctx

        except requests.exceptions.ConnectionError as exc:
            raise RetryableError(f"API 连接失败: {exc}") from exc
        except requests.exceptions.Timeout as exc:
            raise RetryableError(f"API 请求超时: {exc}") from exc
        except Exception as exc:
            raise ConnectorError(f"API 提取失败: {exc}", source="api") from exc

    def _single_fetch(
        self, url: str, method: str, params: dict, body: Any, data_path: str, timeout: int
    ) -> list[dict]:
        resp = self._request(url, method, params, body, timeout)
        return self._extract_data(resp.json(), data_path)

    def _paginated_fetch(
        self, url: str, method: str, params: dict, body: Any,
        data_path: str, timeout: int, pagination: dict,
    ) -> list[dict]:
        """分页提取所有数据。"""
        all_records: list[dict] = []
        page_type = pagination.get("type", "offset")
        page_param = pagination.get("page_param", "page")
        size_param = pagination.get("size_param", "size")
        page_size = pagination.get("page_size", 100)
        max_pages = pagination.get("max_pages", 50)
        total_path = pagination.get("total_path", "")

        page = 1
        while page <= max_pages:
            _params = {**params, page_param: page, size_param: page_size}
            resp = self._request(url, method, _params, body, timeout)
            data = resp.json()
            records = self._extract_data(data, data_path)
            if not records:
                break
            all_records.extend(records)
            logger.debug("分页 %d: 获取 %d 条", page, len(records))

            # 判断是否还有下一页
            if total_path:
                total = _get_nested(data, total_path)
                if total is not None and len(all_records) >= int(total):
                    break
            if len(records) < page_size:
                break

            page += 1
            time.sleep(0.1)  # 限流保护

        return all_records

    def _request(self, url: str, method: str, params: dict, body: Any, timeout: int) -> requests.Response:
        assert self._session is not None
        if method == "POST":
            resp = self._session.post(url, params=params, json=body, timeout=timeout)
        else:
            resp = self._session.get(url, params=params, timeout=timeout)
        resp.raise_for_status()
        return resp

    def _extract_data(self, json_data: Any, data_path: str) -> list[dict]:
        """从 JSON 响应中按路径提取数据列表。"""
        if not data_path:
            if isinstance(json_data, list):
                return json_data
            return [json_data] if isinstance(json_data, dict) else []

        data = _get_nested(json_data, data_path)
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            return [data]
        return []

    def test_connection(self) -> dict[str, Any]:
        try:
            self.connect()
            base_url = self.config.get("base_url", "")
            if base_url:
                resp = self._session.get(base_url, timeout=10)  # type: ignore[union-attr]
                return {"success": True, "message": f"状态码: {resp.status_code}"}
            return {"success": True, "message": "会话创建成功"}
        except Exception as exc:
            return {"success": False, "message": str(exc)}

    def close(self) -> None:
        if self._session:
            self._session.close()
            self._session = None
        super().close()


def _get_nested(data: Any, path: str) -> Any:
    """按 . 分隔的路径从嵌套字典中取值。"""
    keys = path.split(".")
    for key in keys:
        if isinstance(data, dict):
            data = data.get(key)
        elif isinstance(data, list) and key.isdigit():
            idx = int(key)
            data = data[idx] if idx < len(data) else None
        else:
            return None
    return data
