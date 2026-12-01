# 238. Cross-thread Memory

Cross-thread memory uses a stable identity namespace independent of thread IDs.

## Interview practice

Open two threads for one customer and one for another. Assert only the first two can recall the preference.

[Related lessons](../../11-langgraph/) · [Reference](https://docs.langchain.com/oss/python/langgraph/persistence)
