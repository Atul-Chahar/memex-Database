# Templates

This directory contains markdown templates for every page type in the wiki.
The LLM uses these templates when creating new pages during the ingest process.

## Template Types

| Template | Type | For |
|----------|------|-----|
| `daily-log.md` | journal | Daily journal entries |
| `goal.md` | goal | Short-term and long-term goals |
| `health-log.md` | health-log | Workout, nutrition, health tracking |
| `reflection.md` | reflection | Psychology and self-improvement |
| `learning-entry.md` | learning-entry | Articles read, podcasts listened to |
| `paper-note.md` | paper-note | Academic papers |
| `research-thread.md` | research-thread | Evolving research thesis |
| `book.md` | book | Book overview and metadata |
| `book-chapter.md` | book-chapter | Individual chapter notes |
| `meeting.md` | meeting | Meeting notes with decisions and actions |
| `customer.md` | customer | Customer profiles |
| `transcript.md` | meeting | Conversation transcripts |
| `competitor.md` | competitor | Competitor company profiles |
| `dd-target.md` | dd-target | Due diligence evaluation |
| `trip.md` | trip | Trip planning and notes |
| `lecture.md` | lecture | Lecture notes |
| `assignment.md` | assignment | College assignments |
| `idea.md` | idea | Feature ideas and brain dumps |
| `project.md` | project | Active project tracking |
| `person.md` | person | People and contacts |
| `hobby-exploration.md` | hobby-exploration | Hobby deep-dives |

## Usage

When ingesting content, the LLM:
1. Classifies the content type using the signal table
2. Selects the appropriate template
3. Fills in all frontmatter and sections
4. Removes unused optional sections
5. Saves to the correct wiki directory

## Extending

To add a new content type:
1. Create a new template file in this directory
2. Add it to the signal table in CLAUDE.md and AGENTS.md
3. Add the directory to the wiki structure
4. The LLM can now use the new template