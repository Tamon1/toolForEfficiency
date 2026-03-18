import requests
import tldextract
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from loguru import logger


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
}


def get_domain(url: str) -> str:
    ext = tldextract.extract(url)
    if ext.suffix:
        return f"{ext.domain}.{ext.suffix}"
    return ext.domain


def is_same_domain(url1: str, url2: str) -> bool:
    return get_domain(url1) == get_domain(url2)


def fetch_page(url: str, timeout: int = 10) -> str:
    try:
        response = requests.get(url, headers=HEADERS, timeout=timeout)
        response.raise_for_status()
        response.encoding = response.apparent_encoding
        return response.text
    except Exception as e:
        logger.error(f"抓取失败: {url} | {e}")
        return ""


def clean_text_lines(lines: list[str]) -> str:
    cleaned = []
    for line in lines:
        text = line.strip()
        if text:
            cleaned.append(text)
    return "\n".join(cleaned)


def parse_page(html: str, base_url: str) -> dict:
    soup = BeautifulSoup(html, "lxml")

    title = soup.title.get_text(strip=True) if soup.title else "No Title"

    # 简单正文提取：优先 article/main，其次所有 p
    content_lines = []

    article = soup.find("article")
    main_tag = soup.find("main")

    if article:
        content_lines = [tag.get_text(" ", strip=True) for tag in article.find_all(["p", "h1", "h2", "h3", "li"])]
    elif main_tag:
        content_lines = [tag.get_text(" ", strip=True) for tag in main_tag.find_all(["p", "h1", "h2", "h3", "li"])]
    else:
        content_lines = [p.get_text(" ", strip=True) for p in soup.find_all("p")]

    content = clean_text_lines(content_lines)

    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        full_url = urljoin(base_url, href)

        # 只保留 http/https
        if full_url.startswith("http://") or full_url.startswith("https://"):
            links.append(full_url)

    # 去重但保持顺序
    unique_links = list(dict.fromkeys(links))

    return {
        "title": title,
        "content": content,
        "links": unique_links
    }


def classify_page(title: str, content: str, url: str) -> str:
    text = f"{title}\n{content}\n{url}".lower()

    if any(k in text for k in ["contact", "电话", "邮箱", "email", "联系电话"]):
        return "联系方式页"
    if any(k in text for k in ["news", "新闻", "公告", "发布日期", "发布时间"]):
        return "新闻/公告页"
    if any(k in text for k in ["product", "产品", "服务", "solution", "方案"]):
        return "产品/服务页"
    return "普通页面"


def crawl_site(start_url: str, max_pages: int = 10) -> list[dict]:
    visited = set()
    results = []

    # 先抓首页
    first_html = fetch_page(start_url)
    if not first_html:
        return results

    first_parsed = parse_page(first_html, start_url)

    first_item = {
        "title": first_parsed["title"],
        "content": first_parsed["content"],
        "url": start_url,
        "type": classify_page(first_parsed["title"], first_parsed["content"], start_url),
        "link_count": len(first_parsed["links"])
    }
    results.append(first_item)
    visited.add(start_url)

    # 抓同域名一层链接
    for link in first_parsed["links"]:
        if len(results) >= max_pages:
            break

        if link in visited:
            continue

        if not is_same_domain(start_url, link):
            continue

        html = fetch_page(link)
        if not html:
            continue

        parsed = parse_page(html, link)

        item = {
            "title": parsed["title"],
            "content": parsed["content"],
            "url": link,
            "type": classify_page(parsed["title"], parsed["content"], link),
            "link_count": len(parsed["links"])
        }

        results.append(item)
        visited.add(link)

    return results