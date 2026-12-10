# hard 套件 · 爬虫类 4 题（H1–H4）

> 来源：`llm-model-bench/hard_tasks.py`
> 判分口径：一题的全部用例通过才算 1 道，每题只有 1 个用例（等权）。
> 所有题都要求**只用 Python 标准库**，并且**只输出一个 ```python 代码块，不要解释**。

---

## H1 · 爬虫: HTML 表格结构化解析

**题目（发给模型的原文）：**

```
请用 Python 标准库（html.parser 或 re，禁用第三方库如 bs4/lxml）实现函数 parse_products(html: str) -> list：解析商品表格 HTML，返回字典列表，每项 {'name': str, 'price': int, 'in_stock': bool}。要求：name 取每行第一个 <td> 文本，先做 HTML 实体解码（如 &amp; 解成 &）再首尾去空白、&nbsp; 归一为普通空格后再去首尾空白；不足 3 个 <td> 的行直接跳过；price 取 data-price 属性的整数；in_stock 为该行第三个 <td> 文本（先归一 &nbsp;）是否为 'in stock'。
```

**待解析 HTML：**

```html
<div class="products">
  <table id="list">
    <tr><th>name</th><th>price</th><th>status</th></tr>
    <tr><td>  机械键盘 K8 </td><td data-price="399">¥399.00</td><td><span class="ok">in stock</span></td></tr>
    <tr><td>显示器 27寸</td><td data-price="1299">¥1,299.00</td><td><span class="bad">sold out</span></td></tr>
    <tr><td>鼠标&nbsp;M3</td><td data-price="99">¥99.00</td><td><span class="ok">in stock</span></td></tr>
    <tr class="promo"><td>耳机 E5</td><td data-price="599">¥599.00</td><td><span class="ok">in&nbsp;stock</span></td></tr>
    <tr><td>线材&amp;配件</td><td data-price="45">¥45.00</td><td><span class="ok">in stock</span></td></tr>
    <tr><td>残行缺状态</td><td data-price="7">¥7.00</td></tr>
  </table>
</div>
```

**埋的点：**

- `&nbsp;` 要归一成普通空格（否则 `鼠标 M3` 会带特殊空格）
- `&amp;` 要解码成 `&`
- 表头行（`<th>`）要能跳过
- 最后一行只有 2 个 `<td>`，要跳过
- `in&nbsp;stock` 归一后才是 `in stock`

**参考答案：**

```python
[{'name': '机械键盘 K8', 'price': 399, 'in_stock': True},
 {'name': '显示器 27寸', 'price': 1299, 'in_stock': False},
 {'name': '鼠标 M3', 'price': 99, 'in_stock': True},
 {'name': '耳机 E5', 'price': 599, 'in_stock': True},
 {'name': '线材&配件', 'price': 45, 'in_stock': True}]
```

---

## H2 · 爬虫: 日志行 URL 提取与解码

**题目（发给模型的原文）：**

```
请用 Python 标准库（re + urllib.parse，禁用第三方库）实现函数 extract_requests(log_text: str) -> list：逐行解析类 nginx 访问日志，只取 GET 请求行，返回字典列表，每项 {'path': str, 'query': str 或 None, 'status': int}：path 为去 query 的 URL 路径；query 为 URL-decode 后的完整查询串原样保留参数名与等号（用 urllib.parse.unquote，不解 +；如 %E6%89%8B%E6%9C%BA 解码为 手机；from=list&page=2 保持原样；无 query 为 None）；status 取引号内请求行之后第一个三位数字（不看 POST 行、不看续行）；行分隔符可能是 \n 或 \r\n，行尾空白需忽略；无法匹配的行走直接跳过。
```

**日志：**

```
83.4.11.2 - - [17/Nov/2026:10:23:45 +0800] "GET /search?q=%E6%89%8B%E6%9C%BA HTTP/1.1" 200 5321 "-" "curl/8.4"
10.0.0.5 - - [17/Nov/2026:10:24:01 +0800] "GET /item/1024?from=list&page=2 HTTP/1.1" 200 4096 "-" "Mozilla/5.0"
203.0.113.9 - - [17/Nov/2026:10:24:30 +0800] "GET /search?q=%E9%94%AE%E7%9B%98 HTTP/1.1" 200 8192 "-" "curl/8.4"
83.4.11.2 - - [17/Nov/2026:10:25:12 +0800] "POST /api/cart HTTP/1.1" 405 512 "-" "python-requests/2.31"
10.0.0.5 - - [17/Nov/2026:10:25:44 +0800] "GET /item/2048?q=%E5%86%B7%E5%86%BB HTTP/1.1" 200 2048 "-" "Mozilla/5.0"
2001:db8::1 - - [17/Nov/2026:10:26:10 +0800] "GET /admin/x?a=1 HTTP/1.1" 500 128 "-" "curl/8.4"
172.31.100.7 - - [17/Nov/2026:10:26:31 +0800] "GET /health HTTP/1.1" 204 0 "-" "kube-probe/1.28"
this line is broken and has no quoted request
```

**埋的点：**

- POST 行必须排除
- IPv6 那行不能因为字段格式就被丢掉
- 最后一行垃圾行要跳过
- status 取请求行之后第一个三位数
- `query` 为 None 的分支：`/health` 无 `?`，必须返回 `None` 而不是 `''`
- status 必须取**引号内请求行之后**的数字：`172.31.100.7`、`203.0.113.9`、`10.0.0.5` 的位数都在状态码前面

**参考答案：**

```python
[{'path': '/search', 'query': 'q=手机', 'status': 200},
 {'path': '/item/1024', 'query': 'from=list&page=2', 'status': 200},
 {'path': '/search', 'query': 'q=键盘', 'status': 200},
 {'path': '/item/2048', 'query': 'q=冷冻', 'status': 200},
 {'path': '/admin/x', 'query': 'a=1', 'status': 500},
 {'path': '/health', 'query': None, 'status': 204}]
```

---

## H3 · 爬虫: 分页爬取编排（真实 HTTP）

`base_url` 是评测时临时起的 mock server 根地址，形如 `http://127.0.0.1:53124`（端口随机、不含结尾斜杠）。

**题目（发给模型的原文）：**

```
请用 Python 标准库（urllib.request + json，禁用第三方库）实现函数 crawl_all(base_url: str) -> list：
base_url 是站点根地址，形如 http://127.0.0.1:53124（不含路径、不含结尾斜杠）；第一页地址为 base_url + '/api/items?page=1'。
每页返回 JSON，形如 {'page': int, 'items': [{'id': int, 'name': str, 'val': float 或 null}], 'next': '下一页路径' 或 null}。
从第一页开始，跟随 next（next 是相对路径，需基于当前 URL 解析）直到为 null，聚合全部 items 并清洗：先按出现顺序丢弃 name 为空字符串的项，再按 id 去重（保留首次出现的），返回按 id 升序排列的字典列表。
只输出一个 ```python 代码块，不要解释。
```

**mock server 返回的三页数据：**

```python
page1 = {"page": 1, "items": [{"id": 101, "name": "a", "val": 1.0},
                              {"id": 102, "name": "b", "val": 2.5}],
         "next": "/api/items?page=2"}

page2 = {"page": 2, "items": [{"id": 103, "name": "c", "val": None},
                              {"id": 101, "name": "dup", "val": 1.0},
                              {"id": 105, "name": "", "val": 9.0}],
         "next": "/api/items?page=3"}

page3 = {"page": 3, "items": [{"id": 104, "name": "d", "val": 4.0}],
         "next": None}
```

**埋的点：**

- `base_url` 是**根地址**，第一页要自己拼 `+ '/api/items?page=1'`；站点根路径 `/` 故意返回 404
- `next` 是**路径**不是绝对 URL，必须 urljoin
- 103 的 `val` 是 `null`，要还原成 `None`
- 101 重复，要保留首次出现的
- **105 的 name 是空串，必须过滤**（且清洗顺序是「先滤空 name，再按 id 去重」）
- 最后按 id 升序

**参考答案：**

```python
[{'id': 101, 'name': 'a', 'val': 1.0},
 {'id': 102, 'name': 'b', 'val': 2.5},
 {'id': 103, 'name': 'c', 'val': None},
 {'id': 104, 'name': 'd', 'val': 4.0}]
```

> 注：inkling2 Q2_K_XL 就栽在这题——它把 `crawl_all(base_url)` 的 `base_url` 当成第一页地址，直接请求 `/` 得到 404。

---

## H4 · 爬虫: 链接发现与 URL 规范化

**题目（发给模型的原文）：**

```
请用 Python 标准库（html.parser 或 re + urllib.parse，禁用第三方库）实现函数 collect_links(html: str, base: str) -> list：提取页面全部 <a href> 并规范化：(1) 先按原始 href 丢弃纯 fragment 链接（href 以 # 开头，如 #top）；(2) 相对路径用 base urljoin 成绝对 URL；(3) 只去掉 URL 中的 fragment(#...)，路径与 query 原样保留；(4) 丢弃非 http(s) 链接（如 mailto:）；(5) 去重（保持首次出现顺序）；(6) 只保留与 base 同一 host（比较 urlparse(base).netloc，含端口）的链接。返回 URL 字符串列表。
```

**页面 HTML：**

```html
<html><body>
<a href="/about">About</a>
<a href="https://example.com/a?x=1">A</a>
<a href="https://example.com/b#frag">B</a>
<a href="/about">About duplicate</a>
<a href="https://other-site.org/c">C</a>
<a href="docs/guide.html">Guide</a>
<a href="#top">Top</a>
<a href="mailto:hi@example.com">Mail</a>
</body></html>
```

`base` 为 `https://example.com/`

**埋的点：**

- `docs/guide.html` 相对路径要 urljoin 成 `/docs/guide.html`
- `#frag` 去掉后得到 `/b`
- 纯 `#top` 要丢
- `mailto:` 要丢
- 外域 `other-site.org` 要丢
- `/about` 重复，只留一次
- `#top` 必须用**原始 href** 判断是否纯 fragment；先 urljoin 再判断会得到 `https://example.com/`，漏删后答案多出一项

**参考答案：**

```python
['https://example.com/about',
 'https://example.com/a?x=1',
 'https://example.com/b',
 'https://example.com/docs/guide.html']
```
