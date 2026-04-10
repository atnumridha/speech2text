# Worklog Generator Template

## Purpose

Generate a structured day-wise worklog from git commit history and optional Teams/chat context for a given date range. Also supports **incremental tracking** — appending today's work to a running worklog file after each task.

---

## CRITICAL RULES

### Calendar & Work Week

- **ALWAYS verify the actual day of week** using `date` command before generating the worklog:
  ```bash
  for d in <start_date> ... <end_date>; do
    echo "$d = $(date -j -f '%Y-%m-%d' "$d" '+%A')"
  done
  ```
- **Work week is Monday to Friday**. Saturday and Sunday are weekends.
- **Weekend commits (Sat/Sun) must be moved to Monday** — merge them naturally into Monday's worklog. Never create worklog entries for Saturday or Sunday.
- **Only generate entries for Mon-Fri** in the output.

### Date Reference (2026 Calendar)

| Date | Day |
|------|-----|
| Mar 2 | Monday |
| Mar 3 | Tuesday |
| Mar 4 | Wednesday |
| Mar 5 | Thursday |
| Mar 6 | Friday |
| Mar 7 | **Saturday** (weekend) |
| Mar 8 | **Sunday** (weekend) |
| Mar 9 | Monday |
| Mar 10 | Tuesday |
| Mar 11 | Wednesday |
| Mar 12 | Thursday |
| Mar 13 | Friday |
| Mar 14 | **Saturday** (weekend) |
| Mar 15 | **Sunday** (weekend) |
| Mar 16 | Monday |

When in doubt, **always run the `date` command** to confirm.

---

## How to Use

### Mode 1: Generate Full Worklog (On Demand)

```
Generate my worklog using the instructions in @tools/WORKLOG_GENERATOR.md

[PARAMETERS]
- From Date: YYYY-MM-DD
- To Date: YYYY-MM-DD
- Chat Context: (paste Teams/Slack chat below, or write "none")
```

### Mode 2: Append Today's Work (Incremental Tracking)

After completing a task or at end of day, say:

```
Update today's worklog using @tools/WORKLOG_GENERATOR.md
```

The agent will:
1. Check `tools/WORKLOG_CURRENT.md` — the running worklog file
2. Get today's date and verify day of week
3. Pull latest commits from today
4. Append/update today's entry in the running file
5. If it's Monday, also pull Saturday and Sunday commits and merge them in

---

## Running Worklog File

The agent maintains a running worklog at: `tools/WORKLOG_CURRENT.md`

### File Structure

```markdown
# Running Worklog — Week of <Monday Date>

## Monday, <Date>
1. **Task** — Description
2. ...

## Tuesday, <Date>
1. **Task** — Description
2. ...

(grows through the week)
```

### Incremental Update Rules

1. **Read existing file** — Don't overwrite previous days
2. **If today's section exists** — Append new points, don't duplicate existing ones
3. **If today's section doesn't exist** — Create it with all commits since last entry
4. **At week boundary (new Monday)** — Archive previous week to `tools/worklogs/WORKLOG_<YYYY-MM-DD>.md` and start fresh
5. **Compare commits against existing points** — Only add genuinely new tasks

### Auto-Tracking Prompt (for agent rules / cursor rules)

To enable automatic tracking, the agent should be instructed:

> After completing any significant task (feature, bug fix, refactoring, deployment),
> check if `tools/WORKLOG_CURRENT.md` exists. If yes, append a brief entry for
> today's date with what was just completed. Keep entries concise (1-2 sentences).

---

## Instructions for the Agent

### Step 1: Verify Calendar

**ALWAYS run this first:**

```bash
for d in <each date in range>; do
  echo "$d = $(date -j -f '%Y-%m-%d' "$d" '+%A')"
done
```

- Confirm each date's day of week
- Identify which dates are Sat/Sun
- Map weekend work to the following Monday

### Step 2: Discover Git Repositories

Scan the workspace for all git repositories:

```bash
find /Users/atanumridha/Documents/NIMAP/DG/HRApp/cms -maxdepth 2 -name ".git" -type d
```

Known repositories in this workspace:
- `adminapi` — Backend admin REST API (Java/Spring Boot)
- `adminui` — CMS frontend (Angular)
- `authapi` — Authentication & token service (Java/Spring Boot)
- `cmsservice` — CMS backend service (Java/Spring Boot)
- `common_utils` — Shared Java library (JAR)
- `employeeservice` — Employee-facing REST API (Java/Spring Boot)
- `erp_integration_util` — ERP integration Spring Boot utility library
- `firebaseprocessor-amq` — Firebase push notification processor (ActiveMQ)

### Step 3: Extract Commit Logs

For each repository, run:

```bash
for dir in adminapi adminui authapi cmsservice common_utils employeeservice erp_integration_util firebaseprocessor-amq; do
  echo "=== $dir ==="
  cd /Users/atanumridha/Documents/NIMAP/DG/HRApp/cms/$dir
  git log --since="<FROM_DATE>" --until="<TO_DATE + 1 day>" \
    --reverse \
    --format="%n--- Commit: %h | %ad | %s ---" \
    --date=format:"%Y-%m-%d %H:%M" \
    --stat
  echo ""
done
```

### Step 4: Merge Chat Context (if provided)

If the user provides Teams/Slack chat messages:
- Extract **tasks discussed**, **bugs reported**, **requirements received**, **decisions made**
- Map chat items to the corresponding day based on message timestamps or surrounding commit dates
- Prioritize chat context that adds detail beyond what commits show (e.g., discussions about *why* something was done, blockers, coordination with team members, requirements received)
- Ignore casual messages (greetings, "ok", "sure") unless they bracket important context

### Step 5: Generate the Worklog

#### Rules

1. **Group by working day (Mon-Fri only)** — One section per working day in the range
2. **Weekend work goes to Monday** — Saturday and Sunday commits/tasks merge into the following Monday
3. **Minimum 5, target 7 points per day** — Each point should be a *major task*, not a micro-commit
4. **Consolidate related commits** — Multiple commits for the same feature/fix across services become ONE point
5. **Lead with the business outcome** — e.g., "Fixed attendance history returning static data" not "Changed EmployeeService.java"
6. **Include technical depth** — Mention key files, line counts, services affected
7. **Mark NEW modules** — Call out when entirely new modules/screens/services were created
8. **Include coordination tasks** — Bug investigations, discussions with team members, deployment activities
9. **Days with no commits** — Still list tasks if chat context shows work was done (planning, debugging, testing, discussions). If truly idle, write "No activity recorded."

#### Output Format

```markdown
# Daily Worklog: <From Date> - <To Date>

---

## <Day of Week>, <Month Day> (e.g., Monday, March 9)

1. **<Task Title>** — <2-3 sentence description of what was done, why, and impact.
   Key files/services affected. Metrics like lines added/removed if significant.>

2. **<Task Title>** — <Description>

3. ...

(minimum 5, target 7 points)

---

## <Next Working Day>

...
```

#### Point Structure

Each point should follow this pattern:

```
**<Action Verb> <Feature/Component>** — <What was done>. <Why it was needed or what issue it solved>.
<Services affected>. <Key files changed>. <Quantitative impact if notable>.
```

Good action verbs: Implemented, Fixed, Refactored, Created, Deployed, Investigated, Designed, Migrated, Integrated, Resolved, Enhanced, Built, Configured, Optimized

#### Consolidation Rules

| Scenario | Action |
|----------|--------|
| Same commit message across multiple services | Merge into ONE point, list all services |
| Commit + revert + re-commit | Treat as ONE point, mention the iteration |
| Multiple commits for same feature same day | Merge into ONE point with total metrics |
| JAR/library update commits | Fold into the parent feature point |
| Config-only changes (properties, log4j) | Fold into related infrastructure point |
| Genuinely independent tasks | Keep as separate points |
| **Saturday/Sunday commits** | **Merge into Monday's worklog** |

#### Weekend Handling

```
Friday commits  → Friday's worklog
Saturday commits → Following Monday's worklog
Sunday commits   → Following Monday's worklog
Monday commits   → Monday's worklog (along with weekend carry-over)
```

### Step 6: Summary (Optional)

If the date range spans 3+ days, append a summary section:

```markdown
---

## Week Summary

| Day | Theme | Key Deliverables |
|-----|-------|-----------------|
| Mon | ... | ... |
| Tue | ... | ... |
| Wed | ... | ... |
| Thu | ... | ... |
| Fri | ... | ... |

### Top Achievements
1. ...
2. ...
3. ...
```

---

## Example Output

```markdown
# Daily Worklog: March 6 - March 11, 2026

---

## Friday, March 6

1. **Fixed `working_duration` in Attendance History API** — Resolved static data issue
   in attendance history response. Root cause: constant value in response mapping was
   overriding calculated duration. Applied code fix in EmployeeService to override the
   constant. Verified with empid `30816`.

2. **Deployed Holiday List to CMS** — Completed holiday list feature and pushed to
   production. Created menu entry under `settings/holidays`. Deployed CMS with holiday
   list support.

...

## Monday, March 9

(includes Saturday March 7 + Sunday March 8 work merged in)

1. **ERPUtil Spring Boot Migration** — Converted entire erp_integration_util library
   to Spring Boot auto-configuration. Decomposed monolithic ERPUtil.java into 6 modular
   classes. Net result: -2,229 lines of cleanup.

...
```

---

## Notes

- This template is designed for the HRApp CMS multi-repo workspace
- Adjust the repository list in Step 3 if new services are added
- The agent should always run git commands first, then layer chat context on top
- For best results, paste chat messages with timestamps preserved
- **ALWAYS verify day-of-week with the `date` command — never guess**
- **NEVER create worklog entries for Saturday or Sunday**
- The running worklog file at `tools/WORKLOG_CURRENT.md` is the single source of truth for the current week
