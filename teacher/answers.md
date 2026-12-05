# Answers and Classroom Prompts (Teacher Reference)

> The figures below come from `make_mystery.py` (fixed seeds, fully reproducible) and the actual output of `dice_detective.py`.
> Rule: **if any face differs from the expected count (total rolls ÷ 6) by more than 40%, classify the die as loaded**.

---

## 1. Answers for the Four Mystery Records

### mystery_A.csv - Fair Die (300 Rolls)

| Face | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Count | 46 | 42 | 51 | 57 | 55 | 49 |
| Difference from expected 50 | -4 | -8 | +1 | +7 | +5 | -1 |

**Verdict: Fair.** The largest difference is only +7 (+14%), far below 40%.

> Classroom purpose: this is the **control group**. Students need to see what “normal” looks like before they can identify an anomaly.

---

### mystery_B.csv - Face 6 Loaded (Weight 5, 300 Rolls)

| Face | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Count | 31 | 35 | 32 | 27 | 29 | **146** |
| Difference from expected 50 | -19 | -15 | -18 | -23 | -21 | **+96** |

**Verdict: Loaded. Face 6 is high (146 rolls, nearly three times expected); faces 4 and 5 are low at the same time.**

> **Key prompt:** “Why are faces 4 and 5 flagged too? They did not cheat.”
> Answer: probability is conserved. Face 6 took most of the opportunities, so the other faces naturally occurred less often. **The deviation is a system-wide pattern, not an isolated bar.**

---

### mystery_C.csv - Face 4 Rare (Weight 0.35, 300 Rolls) - Hidden Challenge

| Face | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Count | 56 | 53 | 49 | **23** | 59 | 60 |
| Difference from expected 50 | +6 | +3 | -1 | **-27** | +9 | +10 |

**Verdict: Loaded. Face 4 is low (23 rolls, less than half the expected count).**

> **Why this task matters:** face 6 is the tallest bar (60 rolls, only 20% above expected), which is normal. Students may scan the chart and decide it looks fair. **The clue is the unusually short bar.**
> Prompt: “What happens if we check only the tallest bar?” -> The record would be called fair. This introduces the need to check both directions of deviation.

---

### mystery_D.csv - Fair Die with Only 60 Rolls (Small-Sample Test)

| Face | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Count | 8 | 6 | 9 | 12 | 8 | **17** |
| Difference from expected 10 | -2 | -4 | -1 | +2 | -2 | **+7** |

**Verdict: Loaded (face 6 is +70%). But the truth is that this is a completely fair die.**

> **This is the lesson's turning point.** The rule students just learned fails on a fair die.
> Prompt chain:
> 1. “Did the die change?” -> No.
> 2. “What changed?” -> The number of rolls, or the amount of evidence.
> 3. “When can we trust the rule?” -> First check whether the sample is large enough.
> 4. Optional: “How many rolls are enough?” -> There is no absolute answer, but more rolls make the result more reliable.

---

## 2. Why 40% Instead of 30%? (Measured Data)

Using `tolerance_test.py`, each cell runs 400 trials:

| Scenario | N=300 / 30% tolerance | N=300 / 40% tolerance | N=60 / 40% tolerance |
|---|---|---|---|
| **Fair die** (should be near 0%) | **10.2%** <- too high | **1.2%** | **52.5%** <- small-sample evidence |
| Face 6 loaded (should be near 100%) | 100.0% | 100.0% | 100.0% |
| Face 4 rare (should be near 100%) | 99.8% | 98.2% | 88.5% |

**Reading the table:** a 30% tolerance wrongly flags a fair die about once in ten trials; at 40%, false alarms fall to about one percent while the loaded cases remain easy to detect.

---

## 3. Common Student Errors and Responses

| Student answer | What they are thinking | How to respond |
|---|---|---|
| “Face 6 is highest, so it is loaded.” | Equating “highest” with “abnormal.” | Ask why face 4 in group A is also highest (57) but the die is fair. The key is how far from expected, not which face is highest. |
| “Group C looks normal.” | Looking only at the tallest bar. | Compare all six bars with expected, especially face 4. |
| “Every face except 6 is a problem in group B.” | Treating a system-wide effect as independent events. | Face 6 took the probability mass, so the others are naturally low. |
| “The program is wrong because group D was flagged.” | Rejecting a tool when the result conflicts with expectation. | The code is fine; the sample-size condition is not met. |
| “Set tolerance to 0 and it will catch everything.” | Assuming stricter always means more accurate. | Run the fair die ten times: it will be flagged every time. Strict does not mean accurate. |

---

## 4. One-Minute Exit Check (Reference Answers)

> “What two things did we use today to decide whether a die is fair?”

Ideal answers:
- Compare **expected count** (total rolls ÷ 6) with the **actual count**; more than 40% difference means loaded.
- Bonus: also consider **how many rolls** were made; too few rolls make the decision unreliable.
