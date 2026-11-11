# barbell-analytics — Build Plan

I'm building this project to learn data engineering. I write the code; the AI assistant reviews, hints, and quizzes.

## Current phase

**Phase 0 — Setup**  ← update this line whenever I move to a new phase

---

## Phase 0: Setup

**Goal:** an empty repo I understand every file in.

1. Create the repo, add the tutor rules file, README, and `.gitignore`.
2. Create a virtual environment and `requirements.txt` (`duckdb`, `dbt-duckdb`, `requests`).
3. Make the folders Phase 1 needs: `extract/`, `dbt/`, `data/`.
4. Download the OpenPowerlifting bulk CSV by hand and explore it for 20 minutes.

**Checkpoint:** I can explain what a virtual environment is and why `data/` is gitignored. I've written down 5 messy things in the raw CSV.

## Phase 1: Thin end-to-end (local, DuckDB)

**Goal:** one command goes from download to an answered question.
**Learn first:** ELT; raw / staging / mart layers; how dbt turns SQL files into tables.

1. `extract/extract.py`: download and unzip to `data/raw/`.
2. Load the CSV into DuckDB `raw.opl_entries` with a `loaded_at` column.
3. `dbt init`, point at DuckDB, declare the raw table as a source.
4. `stg_opl__entries`: rename to snake_case, cast types.
5. One mart (e.g. median total by sex and weight class).

**Checkpoint:** delete the DuckDB file, rerun everything, get the same answer.
**Interview prep:** "Walk me through your pipeline" in 60 seconds.

## Phase 2: Modeling and tests

**Goal:** clean, tested models with a clearly defined grain.
**Learn first:** grain; facts vs. dimensions; surrogate keys; unpivoting; dbt generic and singular tests.

1. Decide and document the grain of `stg_opl__entries`; find rows that break it (same lifter, same meet, multiple divisions).
2. `int_attempts`: unpivot the 9 attempt columns to one row per attempt; negative weights → `weight_kg` + `is_successful`.
3. `dim_lifters`, `dim_meets`, `fct_attempts`.
4. Tests: `unique`/`not_null` on keys, `accepted_values` on equipment, custom test: best squat = heaviest successful squat.
5. Investigate failing tests before fixing; log findings in README data notes.

**Checkpoint:** `dbt build` passes; every fixed test has a data note.
**Interview prep:** "How did you choose your grain?" "When did a test catch a real data problem?"

## Phase 3: Idempotency and CDC

**Goal:** reruns never duplicate or lose data; I can tell what changed between snapshots.
**Learn first:** idempotency; checksums; MERGE/upsert; row hashing; SCD type 2; dbt incremental models and snapshots.

1. Fingerprint each file (SHA-256) in a `load_audit` table; skip if already loaded.
2. Save downloads under `data/raw/opl/dt=YYYY-MM-DD/`, never overwrite.
3. Hash business columns per row in staging.
4. Make `fct_attempts` incremental with a merge on its key.
5. Add a dbt snapshot on lifters or meets.
6. Simulate a second snapshot (edit, delete, add rows) and confirm each change is detected.

**Checkpoint:** same file twice → identical counts; edited file → inserts/updates/deletes detected.
**Interview prep:** "How do you make a pipeline idempotent?" "How would you backfill last March?"

## Phase 4: Move to the cloud

**Goal:** same pipeline landing in GCS and BigQuery; DuckDB stays the dev target.
**Learn first:** object storage vs. warehouse; service accounts and least privilege; BigQuery partitioning and clustering; dbt targets.

1. GCP project, GCS bucket, BigQuery datasets (raw, analytics), service account — by hand first.
2. Extract uploads raw files to GCS under `dt=` folders.
3. Load GCS → BigQuery raw, keeping the load-audit check.
4. `prod` target in `profiles.yml`; partition `fct_attempts` by meet date, cluster by sex and equipment.
5. Compare bytes scanned with and without a date filter.

**Checkpoint:** `dbt build` passes on both `dev` and `prod`.
**Interview prep:** "Why partition by that column?" "How did you keep credentials out of git?"

## Phase 5: Orchestration

**Goal:** runs itself weekly, retries, alerts on failure.
**Learn first:** DAGs; dependencies; retries; scheduling vs. backfill (`catchup`); idempotent tasks.

1. Airflow locally via Docker Compose (AI may write the compose file, then explain each service).
2. DAG: extract → load → `dbt build` → quality checks.
3. Retries, weekly schedule, failure alert.
4. Break something on purpose and watch.

**Checkpoint:** a scheduled run succeeds untouched; a forced failure alerts.
**Interview prep:** "What happens if a task fails halfway?" "How would you rerun one week?"

## Phase 6: CI and observability

**Goal:** broken code can't merge; bad data gets noticed.

1. GitHub Actions runs `dbt build --target dev` on every PR.
2. dbt source freshness on raw.
3. Row-count check: fail if counts change by more than X% vs. last load (justify X).
4. Work on branches with PRs from now on.

**Checkpoint:** a PR with a broken model shows a red check.
**Interview prep:** "How do you know your data is right?"

## Phase 7: Second source + scale write-up

**Goal:** prove the design holds a new source; prepare the "100× bigger" answer.

1. Log my lifts in a CSV (`date, exercise, set_number, weight_kg, reps, rpe`), landed in GCS.
2. `stg_personal__sets` → maps into `int_attempts`; nothing downstream changes.
3. Estimated 1RM (Epley) compared to `mart_percentiles`.
4. README scaling notes: bytes scanned before/after partitioning; changes at 100× volume.

**Checkpoint:** the second source needed zero mart changes.
**Interview prep:** "How would this design change at much higher volume?"
