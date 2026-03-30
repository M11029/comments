# Daily Work Diary Architecture Options

This document proposes practical ways to build a daily spoken work diary that captures:
- What you did
- How you felt
- Stories/events worth remembering
- Progress over time

## Recommended default (simple + reliable)

**Voice note -> OpenAI transcription -> AI structuring/summarization -> Markdown commit to GitHub**

### Why this is a good default
- GitHub gives version history and an immutable timeline.
- Markdown is easy to read and portable.
- You can later analyze mood/progress trends with scripts.
- Works well with Codex automation.

### Suggested folder structure

```text
logs/
  2026/
    2026-03-29.md
raw_audio/
  2026/
    2026-03-29-standup.m4a
```

### Suggested daily log template

```md
# 2026-03-29

## What I did
- ...

## Feelings / energy
- Mood: 7/10
- Stress: 4/10
- Notes: ...

## Wins
- ...

## Challenges
- ...

## Story / memory worth keeping
- ...

## Tomorrow focus
- ...
```

### Minimal automation flow
1. Record voice note on phone/desktop.
2. Upload to a small script endpoint (or local script).
3. Transcribe with OpenAI transcription endpoint.
4. Ask an LLM to convert transcript into your template.
5. Save `logs/YYYY/YYYY-MM-DD.md`.
6. Commit + push to GitHub (`daily log: YYYY-MM-DD`).

## Option B: Google Drive-centric workflow

**Voice note -> OpenAI transcription -> formatted doc in Google Drive**

Use this if you prefer Docs search/collaboration. You can still mirror to GitHub weekly for backup and history.

Pros:
- Easy search and mobile editing.
- Familiar document UX.

Cons:
- Weaker engineering-style version control than Git.

## Option C: Dual-write (best long-term)

Write to **GitHub + Google Drive**:
- GitHub = source of truth + timeline.
- Google Drive = easy browsing/sharing.

This gives redundancy and flexibility.

## Data model to support tracking improvement

In each daily record include machine-readable fields:

```yaml
date: 2026-03-29
mood: 7
stress: 4
focus: 8
deep_work_hours: 3.5
```

Then add narrative sections below. This enables trend charts later.

## Privacy and security recommendations

- Do not commit secrets or personal identifiers.
- If logs are private, use a private repository.
- Consider encrypting raw audio if it contains sensitive details.
- Add `.gitignore` rules for temporary uploads.

## Practical next step (this week)

- Start with **GitHub-only** for 7 days.
- Keep entries short (2-5 minutes voice each day).
- At week end, review mood/focus trend and iterate template.

## Future enhancements

- Weekly auto-summary (`weekly/2026-W13.md`).
- Tag extraction (people, projects, blockers).
- Search index over transcripts and summaries.
- Lightweight dashboard for mood and productivity trends.
