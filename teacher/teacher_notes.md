# Teacher Notes - Dice Detective: The Secret of a Die

| Item | Details |
|---|---|
| Year group / duration | P6 / 40 minutes (computer room, one or two students per computer) |
| Classroom distribution | Two Windows application folders only: `StudentDiceDetective` and `TeacherDiceDetective` |
| Requirements | Windows computer; no Python, IDE, packages, internet, or source files required |
| Core computational thinking | Abstraction, evaluation, sample size, and pattern recognition |

## 1. Before Class (10 minutes)

1. Copy the complete `release/TeacherDiceDetective/` folder to the teacher computer. Keep `TeacherDiceDetective.exe` and `_internal/` together.
2. Double-click `TeacherDiceDetective.exe` to check that the teacher console opens.
3. Open **Prepare the mystery files** and click **Generate all four CSV files** if the case data needs to be refreshed.
4. Open **Verify** and click **Run verification**. A successful run confirms that the packaged classroom materials are available.
5. Keep the teacher application open during setup. The **Teacher Reference** page contains the notes, answers, and saved experiment outputs.
6. Copy the complete `release/StudentDiceDetective/` folder to each student computer. Keep `StudentDiceDetective.exe` and `_internal/` together.
7. Prepare two physical dice if desired: one normal and one loaded on face 6. Print the worksheet: prediction/verification table on the front, detective record table and exit ticket on the back.

Do not distribute individual `.exe` files. Do not ask students to install Python or open source files. Do not use the `build_student` or `build_teacher` folders; they are temporary packaging folders, not classroom releases.

## 2. Teacher Console Overview

The teacher application replaces the previous command-line and Python workflow.

- **Run a dice experiment:** compare fair, loaded-face-6, and rare-face-4 dice; edit weights and roll count; inspect expected counts and flagged faces.
- **Prepare the mystery files:** generate or inspect the four reproducible mystery records.
- **Verify:** run the packaged classroom checks and save a verification report when needed.
- **Measure the evidence:** compare false-alarm rates across sample sizes and tolerance settings.
- **Teacher Reference:** open this note, the answer key, and saved output files from inside the application.

## 3. Timing

| Time | Activity | Teacher action |
|---|---|---|
| 0-3 min | Hook | Roll two dice ten times each and ask which one has a problem. **Do not reveal the answer.** |
| 3-8 min | Count 60 rolls by hand | Hand out two tally sheets; circulate and find groups that miscount. |
| 8-13 min | Introduce the rule | Explain total rolls ÷ 6 and “more than 40% away”; demonstrate **Run a dice experiment**. |
| 13-22 min | Build a loaded die | In the teacher console, set a high weight for face 6. Ask students to predict before running the experiment. |
| 22-32 min | Dice Detective | Students open `StudentDiceDetective.exe`, complete the **Guess & run** stage, then judge the three case files. |
| 32-37 min | Small-sample test | Use **One more file** to show how the same rule can misclassify a fair die with only 60 rolls. |
| 37-40 min | Wrap-up | Exit ticket: “I used ___ and ___ to decide.” |

## 4. What to Explain to Students

| Idea | Where it appears in the apps | One sentence to say |
|---|---|---|
| Weights | Student **Set up** stage or teacher **Run a dice experiment** page | “These six numbers describe the die’s character. A fair die has six 1s.” |
| Rolls | Roll-count control | “This is how much evidence we collected.” |
| Tolerance | Strictness control and evidence analysis | “This controls how strict our decision is. Too strict and we blame fair dice.” |
| Expected count | Charts and verdict panels | “For a fair die, total rolls divided by six is the expected count for each face.” |

These ideas correspond to abstraction, sample size, evaluation, and evidence awareness. Avoid jargon such as “parameter initialization” with P6 learners.

## 5. Common Problems and Responses

| Symptom | Cause | Response |
|---|---|---|
| Windows reports a missing `python312.dll` | Only the `.exe` was copied | Copy the complete application folder, including `_internal/`. |
| The app does not open from a compressed archive | Windows is blocking files inside the archive | Extract the complete folder to a local drive, then double-click the `.exe`. |
| SmartScreen shows an unknown publisher | The classroom build is unsigned | Select **More info**, then **Run anyway**, subject to school policy. |
| Security software blocks the app | The executable is not yet trusted on that computer | Ask the school administrator to approve the packaged release. |
| A generated case is not visible | The teacher app is displaying an older view | Click **Generate all four CSV files**, then revisit the page. |
| Student results look different after rerunning | Simulation uses random sampling | Use the fixed mystery files for comparison; explain that live experiments vary. |
| Group D is judged loaded | The sample-size concept is not established | Use **One more file** and ask what changed: the die or the amount of evidence? |

## 6. Differentiation and Extensions

- **Fast groups:** Ask them to explain why `mystery_C` is exposed by its shortest bar, or compare tolerance settings in the teacher console.
- **Support groups:** Work through **Set up** and **Guess & run** together before opening the case files.
- **Extension:** Use the teacher console’s evidence analysis to compare 30, 60, 120, 300, and 600 rolls.
- **Next lesson:** Roll two dice together and study the distribution of their sum.

## 7. Assessment Observations

| Look for | Evidence |
|---|---|
| Abstraction | Student predicts which face will be most common before running the experiment. |
| Evaluation | Student records a verdict and identifies evidence faces, rather than only saying “loaded.” |
| Pattern recognition | Student identifies the short face-4 bar in group C, not only the tallest bar. |
| Evidence awareness | Student explains group D with “too few rolls,” not “the program is broken.” |

## 8. Release Checklist

Before sharing the lesson, confirm:

- `release/StudentDiceDetective/StudentDiceDetective.exe` opens.
- `release/StudentDiceDetective/_internal/` is present.
- `release/TeacherDiceDetective/TeacherDiceDetective.exe` opens.
- `release/TeacherDiceDetective/_internal/` is present.
- Students receive only the complete StudentDiceDetective folder.
- Teachers receive the complete TeacherDiceDetective folder.
- No one is instructed to install Python or run `.py` files.
