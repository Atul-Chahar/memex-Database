# Security Review: Memex MCP Server

**Review Date:** 2026-05-13
**Reviewer:** Security Review
**Files Reviewed:**
- `src/tools/url_tools.py`
- `src/wiki.py`
- `src/server.py`
- `src/config.py`
- `src/tools/write_tools.py`
- `src/background_tasks.py`
- `src/cli.py`
- `src/tools/read_tools.py`
- `src/tools/lint_tools.py`
- `src/tools/semantic_tools.py`
- `src/tools/llm_tools.py`
- `src/quality_gate.py`
- `src/semantic_search.py`

---

## Executive Summary

The Memex MCP server has a **medium-risk security posture** with one HIGH severity finding (SSRF in `fetch_url`), several MEDIUM findings, and a few LOW/informational issues. Most code is well-structured with proper path traversal protection, safe subprocess usage, and atomic writes. The primary concerns center on URL validation, content injection in entry points, and missing atomic writes in background tasks.

---

## Findings Detail

### 1. Secrets Management

| Status | Description |
|--------|-------------|
| **PASS** | API keys stored via `env:VAR_NAME` pattern in config.yaml (line 4) — no hardcoded credentials |
| **PASS** | `.env` pattern used correctly; secrets never in source code |
| **WARN** | `os.environ.get(var_name, "")` silently returns empty string if env var missing (config.py:33) |

**Recommended Fix:** Fail fast if required secrets are missing:
```python
resolved = os.environ.get(var_name)
if not resolved:
    raise EnvironmentError(f"Required environment variable {var_name} not set")
return resolved
```

---

### 2. Input Validation — SSRF Vulnerability

| Severity | Location |
|----------|----------|
| **HIGH** | `src/tools/url_tools.py:26` |

**Description:** The `fetch_url` tool accepts a `url` parameter and passes it directly to `httpx.get()` without validating that it points to an external, publicly accessible resource. An attacker could supply URLs like:
- `http://localhost:8080/admin` — access internal admin panels
- `http://169.254.169.254/latest/meta-data/` — cloud metadata service
- `http://192.168.1.1/router admin` — internal network devices

**Recommended Fix:** Validate the URL scheme and destination:
```python
def _validate_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"Invalid URL scheme: {parsed.scheme}")
    blocked_hosts = {"localhost", "127.0.0.1", "0.0.0.0", "::1"}
    if parsed.hostname in blocked_hosts:
        raise ValueError("Cannot fetch localhost addresses")
    if parsed.hostname == "169.254.169.254":
        raise ValueError("Cannot fetch cloud metadata addresses")
```

---

### 3. Path Traversal

| Status | Description |
|--------|-------------|
| **PASS** | `resolve_path` in `wiki.py:18-28` correctly uses `os.path.normpath`, `lstrip("/")`, and resolves to absolute path before checking prefix |
| **PASS** | `write_section` in `wiki.py:64-76` has equivalent protection |
| **PASS** | Subprocess `rg` call in `wiki.py:85-90` passes query as list arg (no shell injection) |

**Note:** The traversal check `resolved == root_str` (wiki.py:69) allows writes to the wiki root directory itself. This is a minor concern since `root_str` is a resolved absolute path, but files written to the root could be unexpected. Not exploitable for true traversal.

---

### 4. Command Injection

| Status | Description |
|--------|-------------|
| **PASS** | `wiki.search()` at `wiki.py:85-90` uses `subprocess.run` with args as list, not shell=True |

No command injection vector found. The search query is passed safely as a subprocess argument, not expanded through a shell.

---

### 5. HTTP Security

| Severity | Location |
|----------|----------|
| **HIGH** | `src/tools/url_tools.py:26` (same as SSRF above) |

**Issues:**
- No URL validation before fetching (SSRF)
- No timeout enforcement beyond the 15s param (acceptable)
- User-Agent is hardcoded "Memex/1.0 (knowledge-base-bot)" (informational only)

**html2text** (`_html_to_markdown` at url_tools.py:31-46) is used for HTML→markdown conversion. This library is designed for safe text extraction and does not execute JavaScript or preserve XSS vectors in markdown format. Content saved to wiki is markdown, which is safe by design.

**Recommended Fix:** See Section 2 for URL validation.

---

### 6. File Write Safety

| Severity | Location |
|----------|----------|
| **MEDIUM** | `src/background_tasks.py:129,188` |

**Description:** Background task methods (`reindex`, `update_hot_cache`) write directly to files using `write_text()` without atomic write protection:

```python
# background_tasks.py:129
index_path.write_text(content, encoding="utf-8")

# background_tasks.py:188
hot_path.write_text(content, encoding="utf-8")
```

If the process is interrupted mid-write, the file will be truncated/corrupted.

**Note:** The MCP tools (`fetch_url`, `write_page`) correctly use atomic write via temp file + rename:
```python
# url_tools.py:119-121
tmp = full_path.with_suffix(full_path.suffix + ".tmp")
tmp.write_text(full_content, encoding="utf-8")
tmp.rename(full_path)
```

**Recommended Fix:** Apply atomic write pattern to background_tasks.py:
```python
tmp = index_path.with_suffix(".tmp")
tmp.write_text(content, encoding="utf-8")
tmp.rename(index_path)
```

---

### 7. XSS / Content Injection

| Status | Description |
|--------|-------------|
| **PASS** | HTML is converted to markdown via html2text, which does not preserve scripts or event handlers |
| **WARN** | User-provided `content` in `add_entry`, `paste_text`, `write_page` is appended/written without sanitization |

**Note:** This is a wiki that stores markdown files, not a web application rendering HTML. Markdown content that looks like HTML (e.g., `<script>`) is stored as literal text, not rendered. However, if the wiki is later rendered by a web viewer that doesn't properly sandbox markdown, there could be XSS. Currently low risk since the wiki is file-based.

**Recommended Fix (defense in depth):** Strip remaining HTML tags if content looks like it could be HTML:
```python
import re
content = re.sub(r"<[^>]+>", "", content)  # Strip any HTML tags
```

---

### 8. Error Messages

| Severity | Location |
|----------|----------|
| **LOW** | `src/tools/url_tools.py:82` |

**Description:** Error messages return the raw exception to the user:
```python
except Exception as e:
    return f"Error fetching {url}: {e}"
```

This reveals the full URL (potentially a privacy concern if URL contains tokens/IDs) and the exception type. Not a critical leak but could aid an attacker in fingerprinting the infrastructure.

**Recommended Fix:**
```python
except httpx.TimeoutException:
    return f"Error fetching {url}: Request timed out"
except httpx.HTTPStatusError as e:
    return f"Error fetching {url}: HTTP {e.response.status_code}"
except Exception:
    return f"Error fetching {url}: Failed to retrieve page"
```

---

### 9. Dependency Vulnerabilities

**Review of pyproject.toml dependencies:**

| Package | Version | Risk |
|---------|---------|------|
| fastmcp | >=3.0 | Acceptable — ensure pinned in production |
| httpx | >=0.27 | **MEDIUM** — httpx versions before 0.27 had SSRF mitigations; ensure >=0.27 |
| pyyaml | >=6.0 | **LOW** — ensure not using unsafe `yaml.load` (config.py uses safe_load — good) |
| python-frontmatter | >=1.1 | LOW |
| html2text | >=2024.0 | PASS — safe HTML→MD library |
| sentence-transformers | >=2.2.0 | LOW — ML model, ensure trusted sources |
| regex | >=2024.0 | LOW |

**Recommended Actions:**
```bash
cd /home/omarchy/Projects/LLM_database_DAM/mcp-server
pip audit  # Check for known vulnerabilities
pip-compile  # Pin all transitive dependencies
```

---

## Additional Findings

### Missing Input Validation on `category` Parameter

| Severity | Location |
|----------|----------|
| **LOW** | `src/tools/url_tools.py:167`, `src/tools/write_tools.py:33` |

The `category` parameter in `paste_text`, `add_entry` uses a `.get()` on a predefined dict. While the default fallback is safe (`"personal/notes.md"`), passing an arbitrary category like `category = "../../../etc"` results in `target = "personal/notes.md"` (falls back safely). No path traversal here, but validation could be tighter.

**Status:** Acceptable — the fallback is safe and intended.

### Global Mutable State in Semantic Search

| Severity | Location |
|----------|----------|
| **LOW** | `src/tools/semantic_tools.py:7-16` |

```python
_SEMANTIC_SEARCH_INSTANCE = None
_WIKI_PATH = None
```

Global mutable singletons are not thread-safe. If the MCP server handles concurrent requests, this could cause race conditions. Not a security vulnerability per se, but could cause incorrect search results.

**Recommended Fix:** Use a lock or per-request instantiation.

---

## Risk Summary Table

| # | Category | Severity | File:Line | Status |
|---|----------|----------|-----------|--------|
| 1 | Secrets management | LOW | config.py:33 | Warn |
| 2 | **SSRF** | **HIGH** | url_tools.py:26 | **Fix required** |
| 3 | Path traversal | PASS | wiki.py:18-28 | OK |
| 4 | Command injection | PASS | wiki.py:85-90 | OK |
| 5 | HTTP security | HIGH | url_tools.py:26 | **Fix required** (same as #2) |
| 6 | File write atomicity | MEDIUM | background_tasks.py:129,188 | Fix recommended |
| 7 | XSS/Content injection | LOW | url_tools.py, write_tools.py | Acceptable risk |
| 8 | Error message disclosure | LOW | url_tools.py:82 | Fix recommended |
| 9 | Dependency vulnerabilities | MEDIUM | pyproject.toml | Audit required |

---

## Recommendations (Priority Order)

1. **Immediate:** Add URL validation to `fetch_url` to prevent SSRF
2. **Immediate:** Pin httpx to `>=0.27.0` in pyproject.toml
3. **High:** Add atomic writes to `background_tasks.py`
4. **Medium:** Improve error messages to not leak exception details
5. **Low:** Fail fast if required env vars are missing
6. **Low:** Run `pip audit` and address findings