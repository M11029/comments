#!/usr/bin/env python3
"""Create and maintain daily work diary entries from transcript text."""

from __future__ import annotations

import argparse
import datetime as dt
import os
from pathlib import Path
from typing import Optional

try:
    from openai import OpenAI
except Exception:  # pragma: no cover - optional dependency at runtime
    OpenAI = None


def read_transcript(args: argparse.Namespace) -> str:
    if args.transcript:
        return args.transcript.strip()
    if args.transcript_file:
        return Path(args.transcript_file).read_text(encoding="utf-8").strip()
    raise ValueError("Provide --transcript or --transcript-file.")


def build_prompt(transcript: str, date_str: str) -> str:
    return (
        "Transform this transcript into a concise work diary in markdown with sections: "
        "What I did, Feelings / energy, Wins, Challenges, Story / memory worth keeping, Tomorrow focus. "
        f"Date is {date_str}. Keep it factual and compact. Transcript:\n\n{transcript}"
    )


def openai_structure(transcript: str, date_str: str, model: str) -> Optional[str]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or OpenAI is None:
        return None

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You convert transcripts into structured work diary markdown."},
            {"role": "user", "content": build_prompt(transcript, date_str)},
        ],
        temperature=0.2,
    )
    return response.choices[0].message.content.strip()


def heuristic_structure(transcript: str, date_str: str) -> str:
    sentence_bits = [x.strip() for x in transcript.replace("\n", " ").split(".") if x.strip()]
    top = sentence_bits[:6]
    what_i_did = top[:3] if top else ["Captured transcript entry."]
    wins = top[3:4] or ["Logged progress for the day."]
    challenges = top[4:5] or ["No explicit challenge recorded."]
    story = top[5:6] or ["No specific story captured."]

    fmt = lambda items: "\n".join(f"- {i}" for i in items)

    return f"""## What I did
{fmt(what_i_did)}

## Feelings / energy
- Mood: TBD
- Stress: TBD
- Notes: {sentence_bits[0] if sentence_bits else 'No feelings note captured.'}

## Wins
{fmt(wins)}

## Challenges
{fmt(challenges)}

## Story / memory worth keeping
{fmt(story)}

## Tomorrow focus
- Continue from today\'s key priorities.
"""


def build_front_matter(args: argparse.Namespace, date_str: str) -> str:
    return (
        "---\n"
        f"date: {date_str}\n"
        f"mood: {args.mood if args.mood is not None else 'null'}\n"
        f"stress: {args.stress if args.stress is not None else 'null'}\n"
        f"focus: {args.focus if args.focus is not None else 'null'}\n"
        f"deep_work_hours: {args.deep_work_hours if args.deep_work_hours is not None else 'null'}\n"
        "---\n\n"
    )


def write_entry(args: argparse.Namespace) -> Path:
    date_value = dt.date.fromisoformat(args.date) if args.date else dt.date.today()
    date_str = date_value.isoformat()
    transcript = read_transcript(args)

    body = None
    if args.use_openai:
        body = openai_structure(transcript, date_str, args.model)

    if not body:
        body = heuristic_structure(transcript, date_str)

    year_dir = Path(args.logs_dir) / f"{date_value.year}"
    year_dir.mkdir(parents=True, exist_ok=True)
    output = year_dir / f"{date_str}.md"

    header = f"# {date_str}\n\n"
    content = build_front_matter(args, date_str) + header + body.strip() + "\n"
    output.write_text(content, encoding="utf-8")
    return output


def add_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--transcript", help="Transcript text.")
    parser.add_argument("--transcript-file", help="Path to transcript text file.")
    parser.add_argument("--date", help="Date in YYYY-MM-DD. Defaults to today.")
    parser.add_argument("--logs-dir", default="logs", help="Base logs directory (default: logs).")
    parser.add_argument("--mood", type=int, help="Mood score 1-10.")
    parser.add_argument("--stress", type=int, help="Stress score 1-10.")
    parser.add_argument("--focus", type=int, help="Focus score 1-10.")
    parser.add_argument("--deep-work-hours", type=float, help="Deep work hours.")
    parser.add_argument("--use-openai", action="store_true", help="Use OpenAI to structure transcript.")
    parser.add_argument("--model", default="gpt-4o-mini", help="Model for --use-openai mode.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Maintain a daily work diary from transcript input.")
    add_args(parser)
    args = parser.parse_args()

    try:
        output = write_entry(args)
    except Exception as exc:
        print(f"Error: {exc}")
        return 1

    print(f"Wrote daily log: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
