# Work Diary Logging (Implemented)

You asked to actually implement daily log maintenance. This repo now includes a runnable script:

- `work_log.py`

It creates/updates a daily markdown entry under `logs/YYYY/YYYY-MM-DD.md` from transcript text.

## Quick start

### 1) Local transcript text

```bash
python work_log.py \
  --transcript "Today I finished the API integration, felt pretty focused, and got blocked on auth callbacks." \
  --mood 7 \
  --stress 4 \
  --focus 8 \
  --deep-work-hours 3.0
```

### 2) Transcript from file

```bash
python work_log.py --transcript-file transcript.txt --mood 6 --stress 5 --focus 7
```

### 3) Use OpenAI for better structuring

```bash
export OPENAI_API_KEY=...
python work_log.py --transcript-file transcript.txt --use-openai --model gpt-4o-mini
```

## Output format

Each file includes YAML front matter for trend tracking plus narrative sections:

- What I did
- Feelings / energy
- Wins
- Challenges
- Story / memory worth keeping
- Tomorrow focus

## Codex workflow suggestion

When you paste a transcript in Codex, ask me to run:

```bash
python work_log.py --transcript-file <path-to-transcript> --mood <1-10> --stress <1-10> --focus <1-10>
```

Then I can commit with a message like:

```text
daily log: YYYY-MM-DD
```

That gives you an auditable, versioned work diary in this same repository.
