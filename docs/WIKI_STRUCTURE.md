# Wiki Structure — Complete Directory Layout & Templates

The full directory structure for the Memex Obsidian vault, covering all 9 Karpathy
LLM Wiki use cases plus Atul-specific additions (EliteFolks, college, hackathons, OSS).

## Directory Tree

```
wiki/
├── README.md                          # Wiki overview, conventions, how-to
├── index.md                           # Global entry point (by category)
├── log.md                             # Chronological feed (append-only)
├── hot.md                             # Hot cache — last session context
├── templates/                         # Page templates (AI uses these)
│   ├── daily-log.md
│   ├── goal.md
│   ├── health-log.md
│   ├── reflection.md
│   ├── learning-entry.md
│   ├── paper-note.md
│   ├── research-thread.md
│   ├── book.md
│   ├── book-chapter.md
│   ├── meeting.md
│   ├── customer.md
│   ├── transcript.md
│   ├── competitor.md
│   ├── dd-target.md
│   ├── trip.md
│   ├── lecture.md
│   ├── assignment.md
│   ├── idea.md
│   ├── project.md
│   ├── person.md
│   ├── hobby-exploration.md
│   └── _README.md                     # How to use and extend templates
├── meta/
│   ├── index.md                       # Master index (auto-updated)
│   ├── log.md                         # Global activity log
│   ├── summary.md                     # Who is Atul + what he's working on
│   ├── tags-index.md                  # Tag taxonomy with backlinks
│   ├── agents/                        # Multi-agent coordination
│   │   └── README.md
│   └── cross-reference-graph.md       # Manual/auto backlink index
├── personal/
│   ├── index.md
│   ├── journal/
│   │   ├── index.md
│   │   └── YYYY-MM-DD.md
│   ├── goals/
│   │   ├── index.md
│   │   ├── yearly/
│   │   │   └── index.md
│   │   └── quarterly/
│   │       └── index.md
│   ├── health/
│   │   ├── index.md
│   │   ├── workouts.md
│   │   ├── nutrition.md
│   │   └── metrics.md
│   ├── learning-log/
│   │   ├── index.md
│   │   ├── articles.md
│   │   └── podcasts.md
│   └── psychology/
│       ├── index.md
│       └── reflections.md
├── research/
│   ├── index.md
│   ├── active-threads/
│   │   └── index.md
│   ├── papers/
│   │   ├── index.md
│   │   ├── 2024/
│   │   └── 2025/
│   └── literature-map.md
├── books/
│   ├── index.md
│   ├── currently-reading.md
│   ├── reading-list.md
│   └── shelf/
│       └── <book-name>/
│           ├── index.md               # Book hub: metadata, rating, thesis
│           ├── characters.md
│           ├── themes.md
│           ├── plot-threads.md
│           ├── quotes.md
│           ├── ch-01.md
│           └── notes.md
├── business/
│   ├── index.md
│   ├── elitefolks/
│   │   ├── index.md                   # Company dashboard
│   │   ├── vision.md
│   │   ├── product/
│   │   │   ├── index.md
│   │   │   ├── roadmap.md
│   │   │   ├── architecture.md
│   │   │   ├── feature-requests.md
│   │   │   └── changelog.md
│   │   ├── meetings/
│   │   │   ├── index.md
│   │   │   └── YYYY-MM-DD-<type>.md
│   │   ├── customers/
│   │   │   ├── index.md
│   │   │   └── <customer-slug>.md
│   │   ├── transcripts/
│   │   │   ├── index.md
│   │   │   └── YYYY-MM-DD-<context>.md
│   │   ├── metrics/
│   │   │   ├── kpi-dashboard.md
│   │   │   └── weekly-reports/
│   │   ├── slack-threads.md
│   │   ├── investor-updates/
│   │   │   └── index.md
│   │   ├── hiring/
│   │   │   └── pipeline.md
│   │   ├── team/
│   │   │   └── index.md
│   │   └── retrospectives/
│   │       └── YYYY-MM-retro.md
│   └── ops/
│       └── processes.md
├── competitive-analysis/
│   ├── index.md
│   ├── market-landscape.md
│   ├── feature-matrix.md
│   └── <competitor-slug>/
│       ├── index.md
│       ├── features.md
│       ├── pricing.md
│       └── positioning.md
├── due-diligence/
│   ├── index.md
│   ├── framework.md
│   ├── pipeline.md
│   └── <target-slug>/
│       ├── index.md
│       ├── financials.md
│       ├── team.md
│       ├── tech-review.md
│       └── recommendation.md
├── travel/
│   ├── index.md
│   ├── upcoming.md
│   ├── bucket-list.md
│   └── trips/
│       └── <trip-slug>/
│           ├── index.md
│           ├── itinerary.md
│           ├── bookings.md
│           └── notes.md
├── learning/
│   ├── index.md
│   ├── college/
│   │   ├── index.md
│   │   ├── sem-<n>/
│   │   │   ├── index.md
│   │   │   ├── deadlines.md
│   │   │   └── assignments.md
│   │   └── assignments-tracker.md
│   └── courses/
│       ├── index.md
│       └── <course-slug>/
│           ├── index.md
│           └── assignments/
├── hobbies/
│   ├── index.md
│   └── <hobby-name>/
│       ├── index.md
│       ├── gear.md
│       ├── techniques.md
│       ├── inspiration-log.md
│       └── projects/
├── projects/
│   ├── index.md
│   ├── idea-inbox.md
│   ├── active/
│   │   └── <project-slug>/
│   │       └── index.md
│   └── archive/
├── people/
│   ├── index.md
│   ├── mentors.md
│   └── contacts/
└── _raw-sources/
    ├── index.md                       # Source file inventory
    ├── assets/                        # Downloaded images
    ├── pdfs/
    ├── meeting-recordings/
    ├── screenshots/
    ├── slack-exports/
    ├── podcast-transcripts/
    ├── course-lectures/
    └── web-clippings/
```

## Templates

### templates/daily-log.md

```markdown
---
id: journal-YYYY-MM-DD
title: "YYYY-MM-DD"
type: journal
category: personal
created: YYYY-MM-DD HH:MM UTC
updated: YYYY-MM-DD HH:MM UTC
tags: [domain:personal, type:journal]
status: draft
source: manual
source-type: manual
date: YYYY-MM-DD
mood: 0
energy: 0
key-themes: []
gratitude: []
cross-refs:
  people: []
  projects: []
  books: []
  topics: []
---

# YYYY-MM-DD

## Morning Pages / Free Write

## Three Wins
1.
2.
3.

## What I Learned

## Health
- Exercise:
- Nutrition:
- Sleep:

## People Interactions

## Tasks Completed
- [ ]

## Open Loops

## Tomorrow
- [ ]
```

### templates/goal.md

```markdown
---
id: goal-<slug>
title: "<Goal>"
type: goal
category: personal
created: YYYY-MM-DD HH:MM UTC
updated: YYYY-MM-DD HH:MM UTC
tags: [domain:personal, type:goal]
status: in-progress
period: <yearly|quarterly|monthly>
start-date: YYYY-MM-DD
target-date: YYYY-MM-DD
progress: 0
cross-refs:
  projects: []
  topics: []
---

# <Goal Title>

## Why This Matters

## Success Criteria

## Key Results / Milestones
- [ ]

## Progress Log
### YYYY-MM-DD
- 

## Obstacles

## Lessons Learned
```

### templates/paper-note.md

```markdown
---
id: paper-<arxiv-id>
title: "<Paper Title>"
type: paper-note
category: research
created: YYYY-MM-DD HH:MM UTC
updated: YYYY-MM-DD HH:MM UTC
tags: [domain:research, type:paper, topic:<>, methodology:<>]
status: draft
source: _raw-sources/pdfs/<filename>
source-type: pdf
arxiv-id: "<id>"
authors: [<strings>]
published: YYYY-MM
venue: "<string>"
one-liner: "<TL;DR>"
score: 0
methodology: []
findings: []
relevance-to-thesis: "<how this fits>"
cross-refs:
  topics: []
  projects: []
---

# <Paper Title>

> **One-liner**: <TL;DR>
> **Score**: <1-10>
> **Authors**: <list>
> **Venue**: <venue>, <date>

## TL;DR (3 sentences max)

## Key Contributions

## Methodology

## Results

## Strengths & Weaknesses
- ✅ 
- ⚠️ 

## How This Connects

## Key Figures / Tables

## Notes & Questions
```

### templates/book-chapter.md

```markdown
---
id: book-ch-<book-slug>-<nn>
title: "<Book>: Ch. <N> — <Chapter Title>"
type: book-chapter
category: book
created: YYYY-MM-DD HH:MM UTC
updated: YYYY-MM-DD HH:MM UTC
tags: [domain:book, type:chapter]
status: draft
source: manual
source-type: manual
book: <book-page-id>
chapter-number: <int>
summary: "<2-3 sentences>"
characters-introduced: []
themes-touched: []
key-quotes: []
cross-refs:
  topics: []
---

# <Book>: Chapter <N> — <Chapter Title>

## Summary

## Key Events

## Characters Introduced / Developed

## Themes

## Key Quotes

## Connections to Previous Chapters

## Questions / Reflections
```

### templates/meeting.md

```markdown
---
id: meeting-YYYY-MM-DD-<type>
title: "<Meeting Title> — YYYY-MM-DD"
type: meeting
category: business
created: YYYY-MM-DD HH:MM UTC
updated: YYYY-MM-DD HH:MM UTC
tags: [domain:startup, type:meeting, project:elitefolks]
status: draft
source: _raw-sources/meeting-recordings/<file>
source-type: audio
date: YYYY-MM-DD
time: HH:MM
attendees: [<person-page-ids>]
decisions: []
action-items:
  - who: <person-page-id>
    what: "<string>"
    deadline: <YYYY-MM-DD>
next-meeting: YYYY-MM-DD
cross-refs:
  people: []
  projects: []
  topics: []
---

# <Meeting Title> — YYYY-MM-DD

## Attendees

## Agenda

## Discussion Points

## Decisions Made

## Action Items
- [ ] <who>: <what> (deadline: <date>)

## Next Steps

## Notes
```

### templates/idea.md

```markdown
---
id: idea-<slug>
title: "<Idea Title>"
type: idea
category: project
created: YYYY-MM-DD HH:MM UTC
updated: YYYY-MM-DD HH:MM UTC
tags: [domain:<>, type:idea, project:<>]
status: inbox
source: "<brainstorm|customer-call|hackathon|college-project>"
source-type: manual
channel: <source>
effort: <small|medium|large>
impact: <low|medium|high>
project-link: <project-page-id>
cross-refs:
  projects: []
  topics: []
---

# <Idea Title>

## One-Liner

## The Problem

## The Idea

## Why Now?

## Effort & Impact
- Effort: 
- Impact: 

## Next Steps
- [ ] Validate
- [ ] Prototype
- [ ] Ship

## Related Ideas
```

### templates/competitor.md

```markdown
---
id: competitor-<slug>
title: "<Company Name>"
type: competitor
category: competitive
created: YYYY-MM-DD HH:MM UTC
updated: YYYY-MM-DD HH:MM UTC
tags: [domain:competitive, type:competitor]
status: in-progress
company-name: "<string>"
website: "<url>"
funding: <bootstrapped|seed|series-a|b|c|public>
founded: YYYY
differentiators: []
cross-refs:
  projects: []
  topics: []
---

# <Company Name>

> **One-liner**: <what they do in one sentence>
> **Funding**: <stage> | **Founded**: <year>
> **Website**: <url>

## Product Overview

## Features (scored 1-10)

## Pricing

## Positioning

## Strengths

## Weaknesses

## Our Response

## Sources & Updates
```

### templates/trip.md

```markdown
---
id: trip-<slug>
title: "<Trip Name>"
type: trip
category: travel
created: YYYY-MM-DD HH:MM UTC
updated: YYYY-MM-DD HH:MM UTC
tags: [domain:travel, type:trip]
status: in-progress
start-date: YYYY-MM-DD
end-date: YYYY-MM-DD
destination: "<city, country>"
purpose: <business|personal|conference|hackathon>
budget: 0
currency: <ISO-code>
people: []
cross-refs:
  people: []
  projects: []
---

# <Trip Name>

## Overview
- **When**: <start> → <end>
- **Where**: <city, country>
- **Purpose**: <reason>
- **Budget**: <amount> <currency>

## Itinerary

## Bookings
| Type | Confirmation | Date | Notes |
|------|-------------|------|-------|

## Packing List

## Notes & Tips
```

### templates/lecture.md

```markdown
---
id: lecture-<course-slug>-<nn>
title: "<Course>: Lecture <N> — <Title>"
type: lecture
category: learning
created: YYYY-MM-DD HH:MM UTC
updated: YYYY-MM-DD HH:MM UTC
tags: [domain:college, type:lecture, course:<>]
status: draft
source: _raw-sources/course-lectures/<file>
source-type: audio
course: <course-page-id>
lecture-number: <int>
date: YYYY-MM-DD
professor: <person-page-id>
topics: []
cross-refs:
  courses: []
  topics: []
---

# <Course>: Lecture <N> — <Title>

## Key Concepts

## Detailed Notes

## Examples / Problems

## Assigned Resources

## Questions
```

### templates/person.md

```markdown
---
id: person-<slug>
title: "<Full Name>"
type: person
category: person
created: YYYY-MM-DD HH:MM UTC
updated: YYYY-MM-DD HH:MM UTC
tags: [domain:people, type:person]
status: draft
role: "<mentor|colleague|professor|friend|contact>"
organization: "<company or school>"
email: "<optional>"
cross-refs:
  projects: []
  topics: []
---

# <Full Name>

## Role & Organization

## Relationship

## Contact Info

## Interactions Log (recent)
| Date | Context | Key Points |
|------|---------|------------|

## Notes
```

### templates/hobby-exploration.md

```markdown
---
id: hobby-<hobby>-<topic>
title: "<Hobby>: <Topic>"
type: hobby-exploration
category: hobby
created: YYYY-MM-DD HH:MM UTC
updated: YYYY-MM-DD HH:MM UTC
tags: [domain:hobby, hobby:<name>]
status: draft
skill-level: <beginner|intermediate|advanced>
phase: <exploration|practice|project|mastery>
cross-refs:
  topics: []
---

# <Hobby>: <Topic>

## What I Learned

## What I Practiced

## Resources Used

## Progress / Milestones

## Next Steps
```

## meta/index.md (Master Index)

```markdown
---
id: index
title: "Memex — Master Index"
type: system
category: system
created: 2026-01-01
updated: auto
tags: []
status: final
rev: 1
---

# Memex — Master Index

## Quick Navigate
- 📝 [[personal/index|Personal]] — Journal, goals, health, psychology
- 🔬 [[research/index|Research]] — Papers, active threads, literature map
- 📚 [[books/index|Books]] — Shelf, currently reading, reading list
- 🏢 [[business/elitefolks/index|EliteFolks]] — Startup hub
- 🎓 [[learning/college/index|College]] — Assignments, deadlines, semesters
- 💡 [[projects/idea-inbox|Idea Inbox]] — Feature requests, project ideas
- 🛠 [[projects/index|Projects]] — OSS, hackathons, active builds
- 🔍 [[competitive-analysis/index|Competitive Analysis]]
- 💰 [[due-diligence/index|Diligence]]
- ✈️ [[travel/index|Travel]]
- 🎨 [[hobbies/index|Hobbies]]
- 👥 [[people/index|People]]

## Personal
<!-- AI auto-updates this section on each ingest -->

## Research

## Books

## Business (EliteFolks)

## College

## Projects

## People

## Travel

## Hobbies

## Recent Activity (from log)
<!-- AI auto-populates last 5 entries -->
```

That is the complete wiki structure.