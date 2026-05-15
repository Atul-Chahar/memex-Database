#!/usr/bin/env python3
"""Memex Wiki CLI — Unified command-line interface for wiki operations.

Commands:
  wiki status          Wiki health overview (score, grade, page counts)
  wiki lint            Run quality checks on all wiki pages
  wiki index           Rebuild meta/index.md from wiki directory
  wiki ingest <path>   Ingest a source file into _raw-sources/
  wiki skill           Print agent skill guide (AGENTS.md)
  wiki search <query>  Search wiki pages (grep-based)
  wiki tasks           Show today's tasks and deadlines
  wiki graph           Knowledge graph analytics (pagerank, clusters, etc.)
"""

import argparse
import json
import shutil
import sys
from pathlib import Path


def _find_wiki_path() -> str:
    from .config import load_config

    config = load_config()
    return config.get("wiki_path", "")


def _find_project_root() -> Path:
    here = Path(__file__).resolve().parent
    for candidate in [here.parent.parent, here.parent]:
        if (candidate / "AGENTS.md").exists() or (candidate / "wiki").is_dir():
            return candidate
    return here.parent.parent


def cmd_status(args):
    from .health_score import WikiHealth

    wiki_path = args.wiki or _find_wiki_path()
    health = WikiHealth(wiki_path)
    result = health.calculate()

    print(f"Wiki Health: {result['score']}/100 (Grade: {result['grade']})")
    print(f"Total pages: {result['total_pages']}")
    if result.get("broken_links"):
        print(f"Broken links: {result['broken_links']}")
    if result.get("stale_pages"):
        print(f"Stale pages: {result['stale_pages']}")
    if result.get("orphan_pages"):
        print(f"Orphan pages: {result['orphan_pages']}")

    print("\nComponent Scores:")
    for component, score in result.get("components", {}).items():
        bar = "█" * int(score) + "░" * (20 - int(score))
        print(f"  {component:30s} {bar} {score:.1f}/20")

    issues = [i for i in result.get("issues", []) if i]
    if issues:
        print("\nIssues:")
        for issue in issues:
            print(f"  - {issue}")


def cmd_lint(args):
    from .quality_gate import QualityGate
    from .wiki import Wiki

    wiki_path = args.wiki or _find_wiki_path()
    wiki = Wiki(wiki_path)
    gate = QualityGate(wiki_path)
    entries = wiki.walk_wiki()

    total = len(entries)
    errors = 0
    warnings = 0
    passed = 0

    print(f"Linting {total} pages...")

    for entry in entries:
        try:
            content = wiki.read_section(entry["path"].replace(".md", ""))
            result = gate.check(content, page_id=entry["path"].replace(".md", ""))
            if result.passed:
                passed += 1
            else:
                errors += len([i for i in result.issues if i["severity"] == "error"])
                if args.verbose:
                    print(f"  FAIL: {entry['path']}")
                    for issue in result.issues:
                        print(f"    [{issue['severity']}] {issue['code']}: {issue['message']}")
            warnings += len(result.warnings)
        except Exception as e:
            if args.verbose:
                print(f"  ERROR reading {entry['path']}: {e}")
            errors += 1

    print(f"\nResults: {passed}/{total} passed, {errors} errors, {warnings} warnings")
    if errors == 0:
        print("All pages pass quality gate.")
    else:
        print("Run with --verbose for details.")
        sys.exit(1)


def cmd_index(args):
    from .background_tasks import BackgroundTasks

    wiki_path = args.wiki or _find_wiki_path()
    bg = BackgroundTasks(wiki_path)
    result = bg.reindex()

    print(f"Index rebuilt: {result['total_pages']} pages")
    print(f"  Categories: {result['categories']}")
    print(f"  Types: {result['types']}")
    print(f"  Indexed at: {result['indexed_at']}")

    if args.hot_cache:
        hot_result = bg.update_hot_cache()
        print(f"  Hot cache: {hot_result}")


def cmd_ingest(args):
    source = Path(args.source)
    if not source.exists():
        print(f"Source not found: {source}")
        sys.exit(1)

    wiki_path = Path(args.wiki or _find_wiki_path())
    raw_dir = wiki_path / "_raw-sources"
    raw_dir.mkdir(parents=True, exist_ok=True)

    dest = raw_dir / source.name
    if dest.exists() and not args.force:
        print(f"Already exists: {dest} (use --force to overwrite)")
        sys.exit(1)

    shutil.copy2(str(source), str(dest))
    print(f"Ingested: {source.name} -> {dest.relative_to(wiki_path)}")
    print(f"Size: {dest.stat().st_size:,} bytes")

    if args.classify:
        print("\nClassification hints:")
        suffix = source.suffix.lower()
        if suffix == ".pdf":
            print("  Type: paper-note or meeting")
            print("  Directory: research/papers/ or business/*/meetings/")
        elif suffix == ".docx":
            print("  Type: meeting or lecture")
            print("  Directory: business/*/meetings/ or learning/courses/")
        elif suffix == ".md":
            print("  Type: varies — check content")
            print("  Directory: depends on content type")
        elif suffix in (".png", ".jpg", ".jpeg", ".gif"):
            print("  Type: varies — needs vision or OCR")
            print("  Directory: _raw-sources/assets/")
        else:
            print(f"  Unknown format: {suffix}")
            print("  Use LLM to classify after ingestion")

    print("\nNext: Run LLM ingest workflow to extract and file content")
    print(f"  wiki page: [[_raw-sources/{source.name}]]")


def cmd_skill(args):
    project_root = _find_project_root()
    agents_md = project_root / "AGENTS.md"
    claude_md = project_root / "CLAUDE.md"

    target = agents_md if agents_md.exists() else claude_md
    if not target.exists():
        print("No AGENTS.md or CLAUDE.md found.")
        sys.exit(1)

    content = target.read_text(encoding="utf-8")
    print(content)


def cmd_search(args):
    from .wiki import Wiki

    wiki_path = args.wiki or _find_wiki_path()
    wiki = Wiki(wiki_path)
    results = wiki.search(args.query, max_results=args.limit)

    if not results:
        print(f"No results for: {args.query}")
        return

    print(f"Found {len(results)} results for '{args.query}':\n")
    for i, r in enumerate(results, 1):
        print(f"{i}. {r['title']}")
        print(f"   Path: {r['path']}")
        if args.verbose and r.get("preview"):
            preview = r["preview"][:150].replace("\n", " ")
            print(f"   Preview: {preview}...")
        print()


def cmd_slides(args):
    from pathlib import Path

    from .slide_gen import SlideGenerator

    wiki_path = args.wiki or _find_wiki_path()
    gen = SlideGenerator(wiki_path)

    if args.preview:
        try:
            from .wiki import Wiki

            wiki = Wiki(wiki_path)
            content = wiki.read_section(args.page_id)
            title = args.page_id.replace("-", " ").title()
            result = gen.convert(content, title=title)
            print(result)
        except Exception as e:
            print(f"Error previewing slides: {e}")
            sys.exit(1)
    else:
        try:
            path = gen.to_file(args.page_id, args.output)
            print(f"Slides saved to: {path}")
            content = Path(path).read_text()
            print(f"\n--- Generated slides ({len(content)} chars) ---")
            print(content[:1000])
            if len(content) > 1000:
                print(f"\n... ({len(content) - 1000} more chars)")
        except Exception as e:
            print(f"Error generating slides: {e}")
            sys.exit(1)


def cmd_tasks(args):
    from .memex_tasks import TaskExtractor

    wiki_path = args.wiki or _find_wiki_path()
    extractor = TaskExtractor(wiki_path)

    if args.digest:
        print(extractor.format_daily_digest())
    elif args.weekly:
        print(extractor.format_weekly_digest())
    elif args.today:
        tasks = extractor.get_today()
        if args.json:
            print(json.dumps(tasks, indent=2))
        elif not tasks:
            print("No tasks due today.")
        else:
            for t in tasks:
                print(f"[{t['type'].upper()}] {t['context'][:100]}")
                print(f"  File: {t['file']} | Due: {t['date']}")
    else:
        tasks = extractor.get_this_week()
        if args.json:
            print(json.dumps(tasks, indent=2))
        elif not tasks:
            print("No tasks this week.")
        else:
            for t in tasks:
                print(f"[{t['days_left']}d] [{t['type'].upper()}] {t['context'][:100]}")
                print(f"  File: {t['file']} | Due: {t['date']}")


def cmd_graph(args):
    from .graph_analytics import GraphAnalytics
    from .token_index import TokenIndex

    wiki_path = args.wiki or _find_wiki_path()
    ga = GraphAnalytics(wiki_path)
    ga.build()

    command = args.graph_command

    if command == "pagerank":
        limit = args.limit or 10
        results = ga.pagerank(top_n=limit)
        print(f"Top {limit} entities by PageRank:\n")
        for i, r in enumerate(results, 1):
            print(f"{i}. {r['entity']} (score: {r['score']:.4f})")

    elif command == "connected":
        results = ga.connected_components()
        print(f"Connected components: {len(results)}\n")
        for i, component in enumerate(results[:10], 1):
            print(f"{i}. Size {len(component)}: {', '.join(component[:5])}"
                  + ("..." if len(component) > 5 else ""))

    elif command == "dead-ends":
        results = ga.dead_ends()
        print(f"Dead-end entities: {len(results)}\n")
        for entity in results[:20]:
            print(f"  - {entity}")
        if len(results) > 20:
            print(f"  ... and {len(results) - 20} more")

    elif command == "neighbors":
        if not args.entity:
            print("Usage: wiki graph neighbors <entity-name>")
            sys.exit(1)
        depth = args.depth or 1
        results = ga.get_entity_neighborhood(args.entity, depth=depth)
        if "error" in results:
            print(results["error"])
        else:
            print(f"Neighborhood of '{args.entity}' (depth {depth}):\n")
            for node in results.get("nodes", []):
                prefix = "→ " if node != args.entity else "★ "
                print(f"  {prefix}{node}")

    elif command == "clusters":
        min_size = args.min_size or 3
        results = ga.clusters(min_size=min_size)
        print(f"Clusters (min_size={min_size}): {len(results)}\n")
        for i, cluster in enumerate(results, 1):
            print(f"{i}. {', '.join(cluster)}")

    elif command == "keyword":
        if not args.term:
            print("Usage: wiki graph keyword <term>")
            sys.exit(1)
        ti = TokenIndex(wiki_path)
        ti.build_from_wiki()
        results = ti.search(args.term, max_results=args.limit or 10)
        if not results:
            print(f"No results for: {args.term}")
        else:
            print(f"Keyword search '{args.term}': {len(results)} results\n")
            for r in results:
                print(f"  - {r['path']} (score: {r.get('score', 'N/A')})")

    elif command == "referenced":
        limit = args.limit or 10
        results = ga.most_referenced(top_n=limit)
        print(f"Top {limit} most referenced entities:\n")
        for i, r in enumerate(results, 1):
            print(f"{i}. {r['entity']} (refs: {r['references']})")

    else:
        print(f"Unknown graph command: {command}")
        print("Available: pagerank, connected, dead-ends, neighbors, clusters, keyword, referenced")
        sys.exit(1)


def main():
    base_parser = argparse.ArgumentParser(add_help=False)
    base_parser.add_argument("--wiki", default=None, help="Path to wiki directory")

    parser = argparse.ArgumentParser(
        prog="wiki",
        description="Memex Wiki CLI — manage your personal knowledge base",
        parents=[base_parser],
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    p_status = subparsers.add_parser("status", parents=[base_parser],
                                     help="Wiki health overview")
    p_status.set_defaults(func=cmd_status)

    p_lint = subparsers.add_parser("lint", parents=[base_parser],
                                   help="Run quality checks on all pages")
    p_lint.add_argument("--verbose", "-v", action="store_true", help="Show per-page details")
    p_lint.set_defaults(func=cmd_lint)

    p_index = subparsers.add_parser("index", parents=[base_parser],
                                    help="Rebuild meta/index.md from wiki")
    p_index.add_argument("--hot-cache", action="store_true", help="Also update hot cache")
    p_index.set_defaults(func=cmd_index)

    p_ingest = subparsers.add_parser("ingest", parents=[base_parser],
                                     help="Ingest a source file into _raw-sources/")
    p_ingest.add_argument("source", help="Path to source file")
    p_ingest.add_argument("--force", action="store_true", help="Overwrite existing")
    p_ingest.add_argument("--classify", action="store_true", help="Show classification hints")
    p_ingest.set_defaults(func=cmd_ingest)

    p_skill = subparsers.add_parser("skill", parents=[base_parser],
                                    help="Print agent skill guide (AGENTS.md)")
    p_skill.set_defaults(func=cmd_skill)

    p_search = subparsers.add_parser("search", parents=[base_parser],
                                     help="Search wiki pages")
    p_search.add_argument("query", help="Search query")
    p_search.add_argument("--limit", "-n", type=int, default=10, help="Max results")
    p_search.add_argument("--verbose", "-v", action="store_true", help="Show previews")
    p_search.set_defaults(func=cmd_search)

    p_tasks = subparsers.add_parser("tasks", parents=[base_parser],
                                    help="Show tasks and deadlines")
    p_tasks.add_argument("--today", action="store_true", help="Today's tasks only")
    p_tasks.add_argument("--week", "--weekly", action="store_true", help="This week's tasks")
    p_tasks.add_argument("--digest", action="store_true", help="Daily digest format")
    p_tasks.add_argument("--weekly-digest", dest="weekly", action="store_true",
                         help="Weekly digest format")
    p_tasks.add_argument("--json", action="store_true", help="JSON output")
    p_tasks.set_defaults(func=cmd_tasks)

    p_graph = subparsers.add_parser("graph", parents=[base_parser],
                                    help="Knowledge graph analytics")
    p_graph.add_argument("graph_command",
                         choices=["pagerank", "connected", "dead-ends", "neighbors",
                                  "clusters", "keyword", "referenced"],
                         help="Graph operation")
    p_graph.add_argument("--entity", help="Entity name (for neighbors)")
    p_graph.add_argument("--depth", type=int, help="Neighborhood depth (for neighbors)")
    p_graph.add_argument("--term", help="Search term (for keyword)")
    p_graph.add_argument("--limit", "-n", type=int, help="Result limit")
    p_graph.add_argument("--min-size", type=int, help="Minimum cluster size")
    p_graph.set_defaults(func=cmd_graph)

    p_slides = subparsers.add_parser("slides", parents=[base_parser],
                                    help="Generate Marp slides from a wiki page")
    p_slides.add_argument("page_id", help="Wiki page ID to convert to slides")
    p_slides.add_argument("--output", "-o", help="Output file path")
    p_slides.add_argument("--preview", action="store_true",
                          help="Preview slide conversion without saving")
    p_slides.set_defaults(func=cmd_slides)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    args.func(args)


if __name__ == "__main__":
    main()
