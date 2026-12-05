# Dice Detective

Dice Detective is a P6 teaching artifact about probability, evidence, sample size, and computational thinking. Students investigate whether dice behave fairly by changing a die model, collecting simulated evidence, making predictions, and judging recorded outcomes.

The project is designed for a 40-minute classroom activity and works offline. The classroom experience is delivered through two Windows GUI applications; students and teachers do not need Python, an IDE, or source files.

## Target Groups

### Students

The student application is designed for P6 learners who already understand basic numbers, tables, and simple comparisons. It introduces probability through visible experiments rather than formal statistical notation.

Students learn to:

- represent a die with six weights;
- make a prediction before collecting evidence;
- compare observed counts with an expected count;
- inspect both unusually high and unusually low faces;
- recognize that a small sample can produce a misleading result.

### Teachers

The teacher application is designed for classroom preparation, live demonstration, evidence analysis, and lesson review. It keeps teacher-only materials and preparation tools separate from the student experience.

### Maintainers and reviewers

The source tree is retained for maintenance, inspection, reproducible data generation, and rebuilding the Windows applications. These development materials are separate from classroom distribution.

## Student Application

The student application guides learners through four stages:

1. **Set up** - adjust six face weights to describe a fair or loaded die.
2. **Guess & run** - predict which face will appear most often, then run the experiment.
3. **Case files** - inspect three mystery records and decide whether each record suggests a loaded die.
4. **One more file** - apply the same rule to a fair die with only 60 rolls and discuss why the result can be misleading.

The interface shows the six counts, expected counts, deviations, and verdicts visually. Students work entirely through the application and do not edit program code.

## Teacher Application

The teacher console supports preparation and analysis through five areas:

- **Dice Experiment** - compare fair, loaded-face-6, and rare-face-4 presets; edit weights and roll counts; view expected counts and flagged faces.
- **Mystery Files** - generate and inspect four reproducible mystery records using fixed seeds.
- **Project Verification** - run the packaged classroom checks and save a verification report.
- **Tolerance & False Alarms** - compare tolerance settings and false-alarm rates across different sample sizes.
- **Teacher Reference** - read the lesson notes, answer key, and saved experiment outputs inside the application.

The teacher console supports lesson preparation without requiring command-line scripts during normal classroom use.

## Shared Learning Model

Both applications use the same dice model and judging logic.

- A fair die has an expected count of `total rolls / 6` for each face.
- A face is flagged when its observed count differs from the expected count by more than 40%.
- The rule checks both directions: a face can be suspicious because it appears too often or too rarely.
- The 60-roll mystery record demonstrates that a fair die can still be flagged when the evidence set is small.

The rule is intentionally simple and visible for P6 learners. It is an educational heuristic, not a formal statistical test.

## Project Structure

```text
dice_detective_codebase/
├── release/
│   ├── StudentDiceDetective/       Classroom student application
│   └── TeacherDiceDetective/       Classroom teacher application
│
├── data/                           Reproducible mystery CSV records
│   ├── mystery_A.csv               Fair die, 300 rolls
│   ├── mystery_B.csv               Face 6 weighted 5, 300 rolls
│   ├── mystery_C.csv               Face 4 weighted 0.35, 300 rolls
│   └── mystery_D.csv               Fair die, 60 rolls
│
├── dice_core.py                    Shared simulation, judging, and CSV engine
├── main.py                         Development entry point for the student GUI
├── teacher_main.py                 Development entry point for the teacher GUI
│
├── ui/
│   ├── dice_detective_app.py       Student GUI implementation
│   ├── teacher_app.py              Teacher GUI implementation
│   └── dice_detective_ui.html      Earlier browser prototype
│
├── student/                        Student script references and teaching examples
├── teacher/                        Teacher analyses, notes, answers, and outputs
├── .vscode/                        Development launch and editor settings
└── *.spec                          PyInstaller packaging specifications
```

The `release/` folders are the classroom-facing product. The source, analysis, documentation, and packaging folders are maintained for project development and review.

## Classroom Distribution

For lessons and pre-class preparation, distribute only these two complete application folders:

- `release/StudentDiceDetective/`
- `release/TeacherDiceDetective/`

Each folder must keep its executable together with the `_internal/` directory. Students receive the StudentDiceDetective folder; teachers receive the TeacherDiceDetective folder. No Python installation, source files, or command-line workflow is required.

## Design Principles

- **Age-appropriate abstraction:** six editable weights make the idea of a loaded die concrete.
- **Prediction before execution:** the student interface requires a guess before the experiment runs.
- **Visible evidence:** charts and verdict panels connect counts to decisions.
- **Reproducible cases:** fixed seeds make the mystery records stable for classroom discussion.
- **Shared engine:** the student and teacher applications use the same core simulation and judging logic.
- **Offline delivery:** the packaged applications use the Python standard library and do not require third-party services.
