# 224. Dynamic Interrupt

A dynamic interrupt pauses for an external value. A checkpointer and stable thread ID support resumption, and the interrupted node can replay.

## Interview practice

Request review for conflicting rules. Move external writes after the pause or protect them with idempotency.

[Related lessons](../../11-langgraph/) · [Reference](https://docs.langchain.com/oss/python/langgraph/graph-api)
