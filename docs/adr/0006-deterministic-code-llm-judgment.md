# ADR-0006: Deterministic Code for Structure, LLM for Content Judgment

**Date**: 2026-04-30
**Status**: accepted
**Deciders**: Atul Chahar, Claude Code (OpenCode agent)

## Context

When an LLM maintains a wiki over time, there's a risk of gradual degradation:
inconsistent formatting, broken links, duplicate pages, corrupted frontmatter.
The LLM makes content decisions; should it also make structural decisions?

This is a real problem. The paper "LLMs Corrupt Your Documents When You Delegate"
(arXiv:2604.15597) demonstrates that over time, LLMs introduce errors into documents
when given full control. The question: how to prevent this?

## Decision

**Deterministic code handles structure (where links go, how files are named, what frontmatter is required). The LLM handles content judgments (what to extract, what to summarize, when to flag a contradiction, whether to update an existing page or create a new one).**

Structure operations are automated by scripts and validators:
- Linking: deterministic NER + alias matching with thresholds
- File operations: atomic write-tmp-then-rename
- Frontmatter validation: schema check on every write
- Index/log updates: scripted, not LLM-driven
- File naming: follows ID generation convention (type-unique-slug)

## Alternatives Considered

### Alternative 1: LLM controls everything
- **Pros**: Simpler to implement initially, no structure validation code
- **Cons**: Gradual degradation, inconsistent formatting, broken links, corrupted frontmatter, exactly what the paper warns about
- **Why not**: The wiki degrades over time. This is an anti-pattern for long-lived knowledge bases.

### Alternative 2: Everything deterministic, no LLM for content
- **Pros**: Perfect consistency, no degradation
- **Cons**: Can't classify content intelligently, can't synthesize, can't flag contradictions, misses the entire point of an LLM wiki
- **Why not**: The LLM's judgment is the core value. The question is how to constrain it, not eliminate it.

## Consequences

### Positive
- Wiki structure stays consistent over hundreds of sessions
- Links and frontmatter remain valid
- Human edits are preserved (guarded by markers)
- LLM can't corrupt the wiki through structural errors

### Negative
- More code to write (validators, linkers, frontmatter checkers)
- LLM may sometimes want to link to something the deterministic linker misses
- Two code paths (content + structure) to maintain

### Risks
- **Over-rigidity**: The deterministic rules might be too strict, preventing useful cross-references. Mitigation: link confidence thresholds (auto-link ≥95, flag ≥85, pending review ≥70).
- **False positives in validation**: Validator might reject valid content due to overly strict rules. Mitigation: validation warnings vs errors distinction.