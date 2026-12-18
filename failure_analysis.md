:::writing{variant="document" id="73522"}
# Enterprise RAG – Failure Analysis

## 1. Objective

Identify the three worst-performing questions from the RAGAS evaluation and classify their failures as retrieval or generation failures.

## 2. Three Worst Questions

| ID | Question | Average RAGAS Score | Failure Type |
|---|---|---|---|
| 1 | [Actual question 1] | [Score] | [Retrieval / Generation] |
| 2 | [Actual question 2] | [Score] | [Retrieval / Generation] |
| 3 | [Actual question 3] | [Score] | [Retrieval / Generation] |

## 3. Failure Analysis

### Question 1
- Expected answer: [Actual expected answer]
- Generated answer: [Actual generated answer]
- Retrieved context: [Relevant context]
- Failure type: [Retrieval / Generation]
- Reason: [Explain the problem]

### Question 2
- Expected answer: [Actual expected answer]
- Generated answer: [Actual generated answer]
- Retrieved context: [Relevant context]
- Failure type: [Retrieval / Generation]
- Reason: [Explain the problem]

### Question 3
- Expected answer: [Actual expected answer]
- Generated answer: [Actual generated answer]
- Retrieved context: [Relevant context]
- Failure type: [Retrieval / Generation]
- Reason: [Explain the problem]

## 4. Fix Applied

**Selected question:** [Question with generation failure]

**Problem:** The generated answer was not sufficiently grounded in the retrieved context.

**Fix:** Improved the generation prompt with strict context-only answering instructions, hallucination prevention and an explicit "I don't know" fallback.

## 5. Re-evaluation

- Original answer: [Original answer]
- Updated answer: [New answer]
- Expected answer: [Ground truth]
- Result: [Improved / Not improved]

## 6. Conclusion

The three worst-performing questions were inspected to identify retrieval and generation problems. One generation failure was addressed by improving the answer-generation prompt. The updated answer was compared with the expected answer to check whether the fix improved response quality.
:::