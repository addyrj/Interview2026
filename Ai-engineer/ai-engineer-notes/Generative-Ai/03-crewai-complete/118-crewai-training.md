# 118. CrewAI Training

**हिंदी में — Feedback से Crew व्यवहार सुधारना**

Feedback को review करके रखें और held-out cases पर बदलाव जाँचें।

## How it works

CrewAI training uses iterative feedback to improve subsequent crew behavior. Maintain separate evaluation examples to see whether feedback transfers.

## Tariff Agent example

During exercises, reviewers flag unsupported classifications. Check whether the resulting configuration reduces unsupported claims on unseen requests.

## Interview question

**How do you distinguish a useful improvement from memorization?**

Use unseen cases including tricky inputs, compare to a baseline and watch for regressions, cost and leakage.

[CrewAI documentation](https://docs.crewai.com/en/concepts/training)
