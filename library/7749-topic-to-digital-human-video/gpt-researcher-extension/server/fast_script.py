"""Fast evidence-to-script pipeline using DuckDuckGo and a single LLM call."""

from __future__ import annotations

import asyncio
import json
import os
import re
import time
from typing import Any, Dict, List
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import json_repair

from gpt_researcher.config import Config
from gpt_researcher.retrievers.duckduckgo.duckduckgo import Duckduckgo
from gpt_researcher.utils.llm import create_chat_completion


class _SilentStreamSink:
    async def send_json(self, _message: Dict[str, Any]) -> None:
        return None


def _string_list(value: Any) -> List[str]:
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


def build_fast_search_queries(topic: str, hypotheses: List[str] | None = None) -> List[str]:
    """Create a small, deterministic query set with no planning LLM call."""
    topic = topic.strip()
    hypothesis_list = _string_list(hypotheses)
    if re.search(r"韩国|韩股|KOSPI|KOSDAQ", topic, re.IGNORECASE):
        candidates = [
            topic,
            f"{topic} Reuters Bloomberg Yonhap timeline",
            f"{topic} KOSPI KOSDAQ 외국인 환율 신용거래 원인",
            f"site:krx.co.kr {topic} 코스피 코스닥 시장조치 공식",
        ]
    else:
        candidates = [
            topic,
            f"{topic} 官方公告 数据 时间线",
            f"{topic} 原因 触发因素 机制 证据",
            f"{topic} 历史 国际比较 反证",
        ]
        if hypothesis_list:
            candidates[-1] = f"{topic} {hypothesis_list[0]} 数据 反证"

    unique = []
    seen = set()
    for query in candidates:
        normalized = " ".join(query.split())
        if normalized and normalized not in seen:
            seen.add(normalized)
            unique.append(normalized)
    return unique[:4]


def _canonical_url(url: str) -> str:
    """Remove fragments and common tracking parameters for source deduplication."""
    try:
        parts = urlsplit(url)
        filtered_query = [
            (key, value)
            for key, value in parse_qsl(parts.query, keep_blank_values=True)
            if not key.lower().startswith("utm_") and key.lower() not in {"ref", "source"}
        ]
        return urlunsplit(
            (parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), urlencode(filtered_query), "")
        )
    except Exception:
        return url


def _source_type(url: str) -> str:
    hostname = urlsplit(url).netloc.lower()
    if any(marker in hostname for marker in (".gov", ".go.kr", "krx.co.kr", "bok.or.kr")):
        return "official"
    if any(
        marker in hostname
        for marker in (
            "reuters.com",
            "bloomberg.com",
            "apnews.com",
            "xinhuanet.com",
            "yonhapnews.co.kr",
            "koreaherald.com",
            "koreatimes.co.kr",
            "sedaily.com",
            "chosun.com",
            "kedglobal.com",
            "caixin.com",
            "cnbc.com",
            "bnnbloomberg.ca",
            "finance.yahoo.com",
            "ft.com",
            "wsj.com",
        )
    ):
        return "major_media"
    return "web"


def _obviously_low_quality(title: str, url: str, snippet: str) -> bool:
    hostname = urlsplit(url).netloc.lower()
    if any(
        hostname == domain or hostname.endswith(f".{domain}")
        for domain in (
            "doubao.com",
            "youtube.com",
            "youtu.be",
            "vk.com",
            "bilibili.com",
            "gemini.google.com",
            "t.me",
        )
    ):
        return True
    normalized_title = title.strip().lower()
    if normalized_title.startswith("403") or "operations too frequent" in normalized_title:
        return True
    if "cloudfront.net" in hostname and len(snippet.strip()) < 80:
        return True
    return False


def _relevant_to_topic(topic: str, title: str, snippet: str, source_type: str) -> bool:
    if not re.search(r"韩国|韩股|KOSPI|KOSDAQ", topic, re.IGNORECASE):
        return True
    if source_type == "official" and "krx" in f"{title} {snippet}".lower():
        return True
    return bool(
        re.search(
            r"KOSPI|KOSDAQ|South Korea|Korea stocks|韩国|韩股|코스피|코스닥|"
            r"SK Hynix|SK海力士|SK하이닉스|Samsung Electronics|三星电子",
            f"{title} {snippet}",
            re.IGNORECASE,
        )
    )


async def collect_duckduckgo_sources(
    topic: str,
    hypotheses: List[str] | None,
    max_sources: int,
) -> tuple[List[str], List[Dict[str, Any]]]:
    """Run four DuckDuckGo searches concurrently and deduplicate their results."""
    queries = build_fast_search_queries(topic, hypotheses)
    per_query = min(8, max(3, (max_sources + len(queries) - 1) // len(queries) + 2))

    async def search_one(query: str) -> List[Dict[str, Any]]:
        retriever = Duckduckgo(query)
        return await asyncio.to_thread(retriever.search, max_results=per_query)

    result_groups = await asyncio.gather(*(search_one(query) for query in queries))
    candidates: List[Dict[str, Any]] = []
    seen_urls = set()
    for query_index, (query, results) in enumerate(zip(queries, result_groups)):
        for result_index, item in enumerate(results):
            url = str(item.get("href") or "").strip()
            canonical = _canonical_url(url)
            if not url or not canonical or canonical in seen_urls:
                continue
            title = str(item.get("title") or "").strip()
            snippet = str(item.get("body") or "").strip()[:900]
            if _obviously_low_quality(title, url, snippet):
                continue
            source_type = _source_type(url)
            if not _relevant_to_topic(topic, title, snippet, source_type):
                continue
            seen_urls.add(canonical)
            candidates.append(
                {
                    "title": title,
                    "url": url,
                    "snippet": snippet,
                    "source_type": source_type,
                    "found_by_query": query,
                    "_query_index": query_index,
                    "_result_index": result_index,
                }
            )

    priority = {"official": 0, "major_media": 1, "web": 2}
    candidates.sort(
        key=lambda source: (
            priority.get(source["source_type"], 3),
            source["_result_index"],
            source["_query_index"],
        )
    )
    selected: List[Dict[str, Any]] = []
    deferred: List[Dict[str, Any]] = []
    seen_hosts = set()
    for source in candidates:
        hostname = urlsplit(source["url"]).netloc.lower()
        if hostname in seen_hosts:
            deferred.append(source)
        else:
            seen_hosts.add(hostname)
            selected.append(source)
    selected.extend(deferred)
    sources = []
    for index, source in enumerate(selected[:max_sources], start=1):
        sources.append(
            {
                "id": f"S{index}",
                **{
                    key: value
                    for key, value in source.items()
                    if not key.startswith("_")
                },
            }
        )
    return queries, sources


def build_fast_script_prompt(
    *,
    topic: str,
    hypotheses: List[str],
    audience: str,
    duration_seconds: int,
    script_count: int,
    sources: List[Dict[str, Any]],
) -> str:
    target_chars = round(duration_seconds * 3.5)
    min_chars = round(target_chars * 0.85)
    max_chars = round(target_chars * 1.15)
    compact_sources = [
        {
            "id": source["id"],
            "title": source["title"],
            "url": source["url"],
            "snippet": source["snippet"],
            "source_type": source["source_type"],
        }
        for source in sources
    ]
    return f"""
你是中文短视频的事实核验编辑和口播编剧。基于下面的 DuckDuckGo 搜索结果，一次完成证据筛选和脚本生成。

主题：{topic}
目标受众：{audience}
目标时长：{duration_seconds}秒
每版正文目标：{min_chars}-{max_chars}个中文字符
用户假设（全部待验证）：{json.dumps(hypotheses, ensure_ascii=False)}
来源：{json.dumps(compact_sources, ensure_ascii=False)}

规则：
1. 搜索摘要可能不完整。只能使用来源明确支持的事实，不得补造数字、时间、人物或因果关系。
2. 核心事件至少由两个相互独立的来源支持，或由一个明确的官方一级来源支持，才能标为 verified。
3. 来源互相冲突或只找到单一普通网页时标为 partial；核心事件无法核实时标为 not_verified。
4. status=not_verified 时 scripts 必须为空。partial 时脚本必须明确说“现有公开信息尚不能完全确认”。
5. 因果结论必须区分“直接触发”“放大机制”和“背景条件”；相关性不能写成因果。
6. 证据卡中的 source_ids 必须引用给出的 S 编号。脚本中的核心事实必须能回指证据卡。
7. 不要在口播正文中朗读网址或 S 编号；把引用放在 supporting_sources。
8. 不提供投资建议，不使用“必涨”“必跌”等确定性预测。
9. 只有证据允许时才生成恰好 {script_count} 版，依次采用：事实解释、反直觉、故事叙事。
10. 只返回合法 JSON，不要 Markdown 或额外说明。

返回结构：
{{
  "status": "verified|partial|not_verified",
  "verification_summary": "一句话说明核验结果和主要不确定性",
  "evidence_cards": [
    {{
      "claim": "可用于脚本的事实或谨慎判断",
      "evidence": "来源具体支持了什么",
      "source_ids": ["S1", "S2"],
      "confidence": "high|medium|low",
      "caveat": "限制或反证"
    }}
  ],
  "angles": [
    {{"name": "角度名", "thesis": "核心观点", "evidence_card_indexes": [0, 1]}}
  ],
  "scripts": [
    {{
      "version": "事实解释版|反直觉版|故事叙事版",
      "title": "标题",
      "hook": "开场钩子",
      "script": "完整连续口播正文",
      "supporting_sources": ["S1", "S2"]
    }}
  ]
}}
""".strip()


def parse_fast_script_response(
    response: str,
    *,
    duration_seconds: int,
    script_count: int,
) -> Dict[str, Any]:
    parsed = json_repair.loads(response)
    if not isinstance(parsed, dict):
        raise ValueError("The script model did not return a JSON object")

    status = str(parsed.get("status") or "not_verified").strip().lower()
    if status not in {"verified", "partial", "not_verified"}:
        status = "not_verified"

    evidence_cards = parsed.get("evidence_cards")
    if not isinstance(evidence_cards, list):
        evidence_cards = []
    evidence_cards = [item for item in evidence_cards if isinstance(item, dict) and item.get("claim")]

    scripts = parsed.get("scripts")
    if not isinstance(scripts, list) or status == "not_verified":
        scripts = []
    normalized_scripts = []
    for item in scripts[:script_count]:
        if not isinstance(item, dict):
            continue
        script = str(item.get("script") or "").strip()
        if not script:
            continue
        normalized_scripts.append(
            {
                **item,
                "script": script,
                "supporting_sources": _string_list(item.get("supporting_sources")),
                "character_count": len(script),
                "estimated_duration_seconds": round(len(script) / 3.5),
                "target_duration_seconds": duration_seconds,
            }
        )

    angles = parsed.get("angles")
    return {
        "status": status,
        "verification_summary": str(parsed.get("verification_summary") or "").strip(),
        "evidence_cards": evidence_cards,
        "angles": angles if isinstance(angles, list) else [],
        "scripts": normalized_scripts,
    }


async def generate_fast_scripts(
    request_data: Dict[str, Any],
    *,
    config: Config | None = None,
) -> Dict[str, Any]:
    """Search concurrently, then make one streaming LLM call for evidence and scripts."""
    started_at = time.monotonic()
    topic = str(request_data["topic"]).strip()
    hypotheses = _string_list(request_data.get("hypotheses"))
    queries, sources = await collect_duckduckgo_sources(
        topic,
        hypotheses,
        int(request_data["max_sources"]),
    )
    if len(sources) < 2:
        return {
            "status": "not_verified",
            "verification_summary": "DuckDuckGo 未返回至少两个独立来源，已停止生成脚本。",
            "search_queries": queries,
            "sources": sources,
            "evidence_cards": [],
            "angles": [],
            "scripts": [],
            "metrics": {
                "source_count": len(sources),
                "llm_calls": 0,
                "elapsed_seconds": round(time.monotonic() - started_at, 2),
            },
        }

    cfg = config or Config()
    planner_llm = os.getenv("FAST_SCRIPT_LLM")
    if planner_llm:
        llm_provider, llm_model = Config.parse_llm(planner_llm)
    else:
        llm_provider, llm_model = cfg.fast_llm_provider, cfg.fast_llm_model

    prompt = build_fast_script_prompt(
        topic=topic,
        hypotheses=hypotheses,
        audience=str(request_data["audience"]),
        duration_seconds=int(request_data["duration_seconds"]),
        script_count=int(request_data["script_count"]),
        sources=sources,
    )
    configured_tokens = int(os.getenv("FAST_SCRIPT_TOKEN_LIMIT", "5000"))
    token_limit = min(max(configured_tokens, 1500), int(cfg.fast_token_limit or 5000), 8000)
    timeout_seconds = min(max(float(os.getenv("FAST_SCRIPT_TIMEOUT_SECONDS", "240")), 30), 600)

    try:
        response = await asyncio.wait_for(
            create_chat_completion(
                model=llm_model,
                llm_provider=llm_provider,
                messages=[
                    {
                        "role": "system",
                        "content": "你是证据优先的中文口播编辑。只输出合法JSON，无法核验就拒绝生成脚本。",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
                max_tokens=token_limit,
                llm_kwargs=cfg.llm_kwargs,
                stream=True,
                websocket=_SilentStreamSink(),
            ),
            timeout=timeout_seconds,
        )
    except asyncio.TimeoutError as exc:
        raise TimeoutError(
            f"Fast script generation exceeded {timeout_seconds:g} seconds; configure a faster FAST_SCRIPT_LLM"
        ) from exc

    result = parse_fast_script_response(
        response,
        duration_seconds=int(request_data["duration_seconds"]),
        script_count=int(request_data["script_count"]),
    )
    result.update(
        {
            "topic": topic,
            "search_queries": queries,
            "sources": sources,
            "metrics": {
                "source_count": len(sources),
                "llm_calls": 1,
                "elapsed_seconds": round(time.monotonic() - started_at, 2),
            },
        }
    )
    return result
