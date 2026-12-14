# Training philosophy

The rules the dashboard's "Today" section follows. Change the numbers here, then the page.
Status: **confirmed 2026-11-08**, revised 2026-11-13 (rotation first, one meaning of overdue, warm-ups not counted),
revised 2026-12-13 (upper and lower sessions instead of one body part a day; rep range 8-10 instead of 8-12).

## 1. Session menu

Four core sessions, in the order you rotate through them, and one extra. Five exercises each,
3 working sets unless noted.

| # | Session | Exercises |
|---|---|---|
| 1 | Upper A | dumbbell press, machine row, shoulder dumbbell press, pec fly machine (4 sets), cable pushdown |
| 2 | Lower A | squat, leg curl, Bulgarian split squat, calf extension, leg raises |
| 3 | Upper B | pull-ups (4 sets), incline press (machine or dumbbell), straight-arm pulldown, cable lateral raises, hammer curls |
| 4 | Lower B | deadlift, hip thrust, leg extension, adductor or abductor, abdominal crunches |
| + | Arms & delts | cable lateral raises, rear delt cable, cable curls, cable overhead extension, lateral abs crunches |

Every upper session trains chest, back and shoulders and every lower session trains legs, so each
of those groups comes up in two of the four core sessions. In the rotation this replaces (Chest,
Shoulders, Back, Legs, Legs + accessories), chest, shoulders and back were each one session in
five: once a week at five sessions a week, and every 11 days at the 3.2 sessions a week of autumn
2026.

**Arms & delts is the fifth day.** The page offers it only when all four core sessions have been
done in the last 7 days and Arms & delts has not. In a week of four sessions or fewer it does not
come up; the arms then get their direct work from the pushdown on Upper A and the curls on Upper B.

Where a slot names two exercises (incline press, adductor or abductor) the page proposes the one
you did longer ago. On the single-leg exercises, start with the left leg and match its reps on the
right.

A PT exercise is a free slot the page cannot plan, so it shows a reminder, not a prescription, on
Lower B and on Arms & delts.

The exercises are the `PLAN` table in the `todaySection` block of `dashboard/template.html`. To
swap one, change it there and in the table above.

## 2. Which session today

Of the four core sessions, pick the **one you did longest ago** (rotation order breaks ties), then
apply the checks below. When you train in order this is simply the next session in the rotation.

- **Rest rule.** A session waits when one of its main groups was trained today or yesterday, and the next longest-ago session is proposed. The waiting session stays first in line, so it comes back as soon as it is rested. Main groups: chest, back and shoulders for the upper sessions, legs for the lower sessions, shoulders, biceps and triceps for Arms & delts. Until 2026-12-13 the wait was two days; a group now gets 6 to 7 sets in a session instead of 12 to 15, and five sessions have to fit in Monday to Friday, so it is one.
- **Fifth day.** When all four core sessions have been done in the last 7 days and Arms & delts has not, Arms & delts is proposed, if it is rested.
- **Overdue.** A group is *overdue* when it has not been trained directly for 9 or more days. Nothing else makes a group overdue. An overdue main group (chest, shoulders, back, legs) that today's session does not cover goes ahead of the rotation: the upper or lower session done longer ago is proposed. Overdue biceps, triceps or core that today's session does not cover become add-ons: 2 sets of the exercise you did most recently for the group, two add-ons at most. An overdue main group is never an add-on, because two sets of it would make its own session wait the next day.

How a logged day is read: it is a lower session when legs have more working sets than the upper
body, Arms & delts when shoulders and arms have more sets than chest and back, and an upper
session otherwise. An upper day is A when chest has more sets than back and B when back has more;
a lower day is A when squats have more sets and B when deadlifts and hip thrusts have more. On a
tie the day fills whichever of the two was done longer ago. A day with only core work is not a
session. Days logged before the change are read the same way, so an old chest day counts as
Upper A, an old back day as Upper B and an old shoulders day as Arms & delts.

A session counts even when it was logged without numbers: an exercise name with no sets means the
exercise was done, and it counts as 3 sets for the rotation, the days-since count and the weekly bars.

The first version let a group under its weekly set minimum count as overdue. At 3 to 4 sessions a
week almost every group is under that minimum most days, so the override fired daily and the
rotation was ignored. The weekly minimum now only colours the bar.

## 3. Weekly volume targets

Working sets per muscle group per rolling 7 days. Sets that hit a group indirectly count half
(pressing counts 0.5 for shoulders and triceps, pulling counts 0.5 for biceps).

**Warm-up sets are not working sets.** The first set of an exercise is a warm-up when it is under
80% of the lightest set that follows and the following sets (at least two) are within 30% of each
other, for example 40, 80, 80, 80. It stays in the log, shown as "warm-up", but is left out of every
set count and of the progression rule.

| Group | Target | Minimum |
|---|---|---|
| Chest, Back, Shoulders | 10 | 6 |
| Legs | 20 | 12 |
| Biceps, Triceps, Core | 6 | 4 |

Legs are set at double the other big groups (your call, 2026-11-14): the group covers quadriceps,
hamstrings, glutes, adductors and calves, and it has two of the four core sessions.

Why these numbers: meta-analyses put the hypertrophy dose-response at roughly 10+ weekly sets per
muscle with diminishing returns above that, a minimum effective dose around 4 fractional sets, and
the largest return per set between about 5 and 12 sets. Twice-weekly exposure per muscle beat
once-weekly when volume was equal.

One pass through the four core sessions gives 10 direct sets for chest, 10 for back, 6 for
shoulders, 24 for legs, 3 for biceps, 3 for triceps and 6 for core. Arms & delts adds 6 for
shoulders and 3 each for biceps, triceps and core. At four sessions a week one pass is one week; at
three it is three quarters of that. Shoulders, biceps and triceps reach their targets through the
half credit from pressing and pulling.

## 4. Progression (double progression)

Rep range 8-10 on every working set (8-12 until 2026-12-13; 10 is the number you already train to).

- All sets reached 10 last time: add weight, +5 lb, or +2.5 lb when the weight is under 20 lb (cable lateral raises, rear delt cable).
- Any set fell under 8: drop one step, or repeat the weight and aim for 8s.
- Otherwise: same weight, until every set is at 10.

Bodyweight exercises (pull-ups, dips): when all sets reach 10, add 5 lb; when under 8 with added
weight, remove it.

## 5. Session size

5 exercises, 3 working sets each (4 on pec fly and pull-ups), 15 to 16 sets, about an hour. The
exercises of a session are fixed (section 1), so the same lifts come back every time and double
progression has something to work on. Until 2026-12-13 the page drew 4 to 5 exercises from your
last six sessions of a group.

A set logged with a weight and no reps is read as 10 reps, which is the top of the range. So a
blank means "I got all 10": write the reps down whenever you got fewer, or the page will tell you
to add weight too early.

## 6. What the page shows

For today: the session name and why (next in rotation, fifth day, or which group is overdue), your last four
sessions, the session's five exercises with last performance (sets × reps @ weight), the suggested weight and rep
target, and any overdue add-on with the days since it was trained. Plus a 7-day bar per group
against target and minimum, labelled with the days since the last direct training. The number is direct
sets only; the bar shows direct sets in blue and the half credit from indirect work in orange.
