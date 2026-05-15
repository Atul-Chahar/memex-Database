---
id: memex-market-research-2026
title: "Memex Market Research — AI Knowledge OS TAM/SAM/SOM & Pricing (2026)"
type: research-thread
category: research
created: 2026-05-14
updated: 2026-05-14
tags: [domain:research, topic:market-sizing, type:research, project:memex]
status: final
rev: 1
source: "manual"
source-type: manual
---

# AI-Augmented PKM Tools & Local-First AI Productivity: Market Research Report

*Generated: 2026-05-14 | Research Coverage: 2025-2026 | Confidence: Medium-High*

## TAM / SAM / SOM Estimates

### Methodology Note

Precise segmentation for niche sub-markets is challenging because most research houses aggregate PKM into the broader **Knowledge Management Software** or **AI Productivity Tools** markets. The estimates below triangulate from multiple sources and clearly label inference vs. direct data.

### Total Addressable Market (TAM)

The global AI software market is estimated at approximately **$274 billion in 2025**, growing to nearly **$800 billion in 2028** (Statista, 2025). The knowledge management software market was valued at approximately **$43-45 billion in 2024**, projected to reach **$80-100 billion by 2030** at a CAGR of ~10-13%.

### Serviceable Addressable Market (SAM)

The **note-taking and PKM application market** specifically is substantially smaller. A reasonable SAM estimate for 2025 is **$3-6 billion globally**, comprising:
- Consumer and prosumer paid subscriptions to tools like Notion, Obsidian Sync, Bear Pro, Craft Plus, Notesnook, Capacities Pro
- Commercial/organizational licenses for team deployments
- AI add-on subscription revenue layered on top of free tiers

### Serviceable Obtainable Market (SOM)

For a new entrant with a privacy-first, local AI, open-source + optional hosted model:

- **Near-term SOM (Year 1-2):** $20-50M globally, targeting the ~5-10M developers and technical knowledge workers
- **Mid-term SOM (Year 3-5):** $100-300M, expanding to researchers and knowledge workers in regulated industries

> **For a new entrant's business plan**, a TAM/SAM/SOM of $50B / $5B / $50-200M for Years 1-3 respectively is defensible.

## Pricing Benchmarks (2026)

| Tool | Free Tier | Entry Paid Tier | Mid Tier | Enterprise |
|---|---|---|---|---|
| Notion | Yes (limited) | $10/mo (Plus) | $20/mo (Business) | Custom |
| Obsidian | Yes (full) | $4/mo (Sync) | $8/mo (Publish) | $50/yr (Commercial) |
| Bear Pro | Yes | $2.99/mo | — | — |
| Craft | Yes (1500 blocks) | ~$4.75/mo (Plus) | ~$9/mo (Family) | ~$45/mo (Team) |
| Notesnook | Yes (50MB/mo) | ~$2.25/mo (Essential) | ~$3.95-7.90/mo (Pro) | — |
| Capacities | Yes (full core) | ~$8-15/mo (Pro) | — | — |
| Cursor | Yes (limited) | $20/mo (Individual) | $40/user/mo (Teams) | Custom |

**Key adjacent benchmark**: Cursor at $20/month Individual tier with "Privacy Mode" = direct proxy for what developers will pay for local AI + privacy.

## Buyer Segments

| Segment | Priority | Willingness to Pay | Rationale |
|---|---|---|---|
| Developers / Technical | **#1** | $10-40/mo | High willingness to pay, MCP resonates, privacy advocates |
| Researchers | #2 | $5-25/mo | Large underserved population, citation/knowledge graph alignment |
| Knowledge Workers | #3 | $5-20/mo | Large market but heavily contested by Notion |
| Enterprise | #4 (long-term) | $20-50+/user/mo | High ASP but requires SOC2, SAML, compliance certs |
| Students | #5 (bottom-up) | $0-10/mo | Free tier strategy to convert post-graduation |

## Revenue Models That Work in This Space

1. **Freemium + Tiered Subscription** (Most Common): Notion, Craft, Notesnook, Capacities. Conversion rates 2-8% normal, top products see 10-15%.

2. **One-Time Purchase + Add-On Services** (Obsidian model): Core app free, revenue from sync ($4/mo), publish ($8/mo), Catalyst ($25 one-time), commercial ($50/yr). Investor-independent, profitable.

3. **Open-Source + Paid Support / Enterprise** (Logseq, AppFlowy, AFFiNE model): Core open-source, commercial license and support contracts for enterprises. Classic Red Hat model.

4. **Hybrid: Open-Source Core + Hosted Cloud Version** (recommended for Memex): Fully open-source, hosted cloud version with managed AI + sync at $10-15/month. GitLab-style dual offering. Most aligned with privacy-first positioning.

## Recommended Pricing Tiers for Memex

| Tier | Price | What It Includes |
|---|---|---|
| **Open Source** | $0 | Full feature set, self-hosted, local AI only, no cloud sync, community support |
| **Cloud** | $10/month | Everything in OSS + managed cloud sync + hosted AI inference + email support |
| **Pro** | $18/month | Everything in Cloud + larger models, more credits + priority support + beta access |
| **Team (≤10)** | $35/user/month | Everything in Pro + shared team vault + admin panel + 1yr version history |
| **Enterprise** | Custom ($20-30/user/mo) | SSO/SAML + audit logs + data residency + dedicated support |

Yearly discount: 20% off (matching Notion). Educational: 50% off for students/faculty.

## Key Market Trends (2025-2026)

1. **AI-Native Over Cloud-Native**: Users increasingly prefer tools where AI runs locally or with zero-data-retention guarantees. Notion Enterprise added zero data retention in 2025. Cursor added Privacy Mode. Obsidian's popularity is partly driven by local-first architecture.

2. **MCP-First Architecture as Category Signal**: Anthropic's MCP (late 2024) is rapidly becoming the standard. PKM tools that expose MCP servers gain significant ecosystem advantage. No major PKM has native MCP support yet — wide-open opportunity.

3. **Knowledge Graph Features Becoming Table Stakes**: Backlinks, graph views, bidirectional linking are expected. AI is now the next differentiator layer on top of knowledge graphs.

4. **Voice Capture as Emerging Input**: Several tools adding voice-to-notes. Quality and context-awareness of AI transcription/summarization matters more than the voice input itself.

5. **Generative AI in Trough of Disillusionment** (Gartner Hype Cycle 2025): ~37% of workforce disrupted by AI but organizations struggling to demonstrate ROI. AI features that are genuinely useful will survive; AI features added as marketing bullets will be abandoned.

6. **Privacy Regulation as Growth Driver**: GDPR, CCPA, HIPAA creating enterprise demand for tools where data doesn't leave the device. On-device inference solves compliance at architecture level.

## Open Source Sustainability Models

| Project | Model | Status |
|---|---|---|
| **Obsidian** | Free core + paid add-ons ($4-8/mo sync/publish) | Bootstrapped, independent, profitable |
| **Logseq** | Open-source (AGPL) + fiscal sponsor + commercial partnerships | Community-funded, lean |
| **AppFlowy** | Open-source (AFL-3.0) + cloud version planned | VC-backed, building cloud |
| **AFFiNE** | Open-source + AFFiNE Cloud ($5/mo) + enterprise | VC-backed, commercializing |
| **GitLab** | Open-source (MIT) + GitLab.com SaaS + Enterprise | Public company, >$700M ARR |
| **Elastic** | Open-source (Apache 2.0) + Elastic Cloud + Enterprise | Public company, >$1B ARR |

**Key insight**: Most successful open-source sustainability models share: (1) open core with free base, (2) voluntary supporter tiers, (3) usage-based cloud services that scale with user value.

## Recommendations

**Product Positioning**: "The privacy-first, open-source PKM tool for people who think with AI — all data stays local, MCP-powered, voice-enabled."

**Key differentiators**:
1. **100% local AI inference** — no data leaves device for AI processing
2. **MCP-first architecture** — first-class MCP server/client support
3. **Voice capture** — native voice-to-note with automatic AI summarization
4. **Knowledge graph + semantic search** — graph-based organization with vector similarity search
5. **Open-source** — auditable code, no vendor lock-in

**Market Entry Strategy**:
- Phase 1 (Months 1-12): Developers/technical early adopters via Product Hunt, X, r/selfhosted, r/LocalLLaMA, r/Obsidian, Hacker News
- Phase 2 (Months 6-18): Researchers via academic Twitter, research newsletters, Zotero integration
- Phase 3 (Months 12-36): Enterprise via direct sales, LinkedIn, compliance-focused conferences

## Sources

1. [Notion Pricing](https://notion.so/pricing) — accessed 2026-05-14
2. [Obsidian Pricing](https://obsidian.md/pricing) — accessed 2026-05-14
3. [Bear Pro](https://bear.app/faq/features-and-price-of-bear-pro/) — accessed 2026-05-14
4. [Craft Pricing](https://craft.do/pricing) — accessed 2026-05-14
5. [Notesnook Pricing](https://notesnook.com/pricing) — accessed 2026-05-14
6. [Capacities](https://capacities.io) — accessed 2026-05-14
7. [Cursor Pricing](https://cursor.com/pricing) — accessed 2026-05-14
8. [Gartner: Enterprise Guide to Generative AI](https://www.gartner.com/en/topics/generative-ai)
9. [Statista: AI Software Market](https://www.statista.com/outlook/tc/software/ai-software/worldwide)
10. [Mordor Intelligence: Knowledge Management Market](https://www.mordorintelligence.com/industry-reports/knowledge-management-market)
11. [McKinsey Global Institute: Economic Potential of Generative AI](https://www.mckinsey.com/)