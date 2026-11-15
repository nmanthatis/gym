# gym

Analysis pipeline for the "Workout Monitoring" Google Sheet. The sheet stays the place to log;
this folder turns its CSV export into tidy tables and a static dashboard.

## Run

```
python scripts/update.py
```

then open `dashboard/index.html` in a browser. Steps, individually:

| script | does |
|---|---|
| `scripts/fetch.py` | downloads the Log tab to `data/raw/log.csv` (sheet must stay link-viewable) |
| `scripts/clean.py` | normalizes it into `data/clean/*.csv` and writes `data/clean/anomalies.csv` |
| `scripts/build_dashboard.py` | embeds the clean data into `dashboard/template.html` -> `dashboard/index.html` |

Python 3.12, standard library only.

## Today section

The dashboard opens with a suggested session for today. The rules (rotation, overdue override,
weekly set targets, double progression) are written in `PHILOSOPHY.md`; the implementation is the
`todaySection` block in `dashboard/template.html`. Change the numbers in both places together.

## Muscle map

Under Today, a front and back body figure is shaded by working sets per muscle in the last 10 days.

- `config/exercise_muscles.csv` says which muscles each exercise trains: `primary` muscles get the
  full set, `secondary` muscles half a set (`;` separated). An exercise without a row credits the
  main muscles of its group (`FALLBACK` in the `muscleMap` block of `dashboard/template.html`).
- The 25 muscle names are the keys of `NAME` in that block: `chest-upper`, `chest-lower`,
  `delt-front`, `delt-side`, `delt-rear`, `traps-upper`, `traps-mid`, `lats`, `teres`,
  `lower-back`, `biceps`, `triceps`, `forearm`, `abs-upper`, `abs-lower`, `obliques`, `serratus`,
  `glute-med`, `glute-upper`, `glute-lower`, `quads`, `adductors`, `hamstrings`, `calves`, `tibialis`.
- The figure draws chest, front deltoid, rear trapezius and gluteus maximus as single shapes; the
  page cuts each in two along a line (`cutOf`) to get upper and lower chest, front and side
  deltoid, upper and mid trapezius, upper and lower gluteus maximus. The other regions come from
  the figure's own shapes (`regionOf`).

The figure's outline and muscle paths are in
`config/body_paths.json`, extracted with `scripts/extract_body.py` from
[react-native-body-highlighter](https://github.com/HichamELBSI/react-native-body-highlighter)
(MIT, licence text in `config/body_paths.LICENSE.txt`).

## Session time from Garmin (optional)

`scripts/fetch_garmin.py` reads your strength activities from the Garmin Connect Personal API and
writes `data/clean/garmin.csv` (date, start time, minutes, type). The page then shows a Session
time section and an average-length tile. Nothing else is stored: no heart rate, calories, names
or locations, and only gym sessions (`GYM_ACTIVITY_TYPES`).

Setup, once:

1. Create a key at <https://connect.garmin.com/app/settings/personalApiToken> (Create Key, pick an
   expiry). It is shown once.
2. In the GitHub repository: Settings -> Secrets and variables -> Actions -> New repository
   secret, name `GARMIN_PERSONAL_API_KEY`, value the key.
3. Run the workflow from the Actions tab. Its log prints how many activities came back, the
   date range and the activity types seen (counts and field names only, never values).

Without the secret the step is skipped. If the key expires the build still succeeds and the page
footer says session times were not refreshed; make a new key and update the secret. To run
locally, set the same environment variable before `python scripts/update.py`. Never commit the key.

## Hosted version

`.github/workflows/update.yml` runs the same three steps on GitHub Actions every day at 09:00 UTC
(and on demand from the Actions tab), then publishes the `dashboard/` folder to GitHub Pages.
The built `index.html` and the cleaned tables are not committed; the workflow regenerates them.
One-time setup in the repository: Settings -> Pages -> Source: **GitHub Actions**.

## Clean tabs in the workbook

The workbook has two extra tabs, **Clean sessions** and **Clean sets**, each a single `IMPORTDATA`
formula pointing at the published CSVs (`https://nmanthatis.github.io/gym/data/exercises.csv` and
`.../sets.csv`). They refresh on their own after each daily build, so they are a live view of the
cleaned log, not a copy to edit.

## Conventions the cleaner applies

- weight but no reps -> 10 reps (`reps_defaulted=1` in `sets.csv`, shown as `*` in the dashboard)
- reps but no weight -> bodyweight set (`bodyweight=1`)
- a negative weight is machine assistance; pull-ups at 40 lb or more before March 2024 and dips at
  20 lb or more before July 2024 are converted (`ASSIST_RULE` in `clean.py`); assisted sets count for nothing but reps
- on pull-ups, dips and muscle-ups a weight-only value under 15 is a rep count typed into the weight column
- weights are lb; exercise names are mapped through `config/exercise_map.csv`
  (raw spelling -> canonical name, muscle group, and how the columns are read:
  `weight`, `reps`, `seconds`, `mixed`, `cardio`, `other`)
- a mapped exercise name found in the Comments or BodyWeight column fills in a missing name,
  or overrides a wrong one (logged in `anomalies.csv`)
- an unnamed data row directly under a named empty row takes that name
- date typos that jump back by about a year are corrected to the neighbouring year
- `?`, `(`, `)` are stripped from numbers; a weight under 15 next to reps over 30 is swapped
- lateral raises are two exercises, cable and machine: a row logged as plain `Sh: Lateral Raises`
  becomes `Sh: Machine Lateral Raises` when its heaviest set is over 25 lb, otherwise
  `Sh: Cable Lateral Raises` (`SPLIT_BY_WEIGHT` in `clean.py`)
- a warm-up is a first set under 80% of the lightest later set, when at least two later sets are
  within 30% of each other; it is kept with `warmup=1` in `sets.csv` and not counted in `sets`
  (`warmup_sets` in `exercises.csv`)
- an exercise name with no sets is kept with flag `no_sets`; the Today section counts it as done
- on a weighted exercise, reps over 30 are a typo: with a weight the reps are dropped (defaulted to
  10, flag `reps_implausible`); with no weight the value is a weight typed in the reps column
  (flag `weight_in_reps_column`)

Anything the script changed, guessed or dropped is listed in `data/clean/anomalies.csv` with the sheet row number.

## Adding a new exercise name

Run `clean.py`; it prints `UNMAPPED names`. Add a line to `config/exercise_map.csv` and re-run.
