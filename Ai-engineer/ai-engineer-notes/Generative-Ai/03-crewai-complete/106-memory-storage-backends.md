# 106. Memory Storage backends

**हिंदी में — Memory storage backends**

Storage चुनते समय isolation, deletion और restore भी test करें।

## How it works

A memory backend must fit the retrieval and lifecycle guarantees the application needs. Local persistence suits single-worker development. Shared services need a concurrency and access model.

## Tariff Agent example

Test that a tariff worker can read memories after restart and that account deletion removes records from retrieval and derived indexes.

## Interview question

**How do you migrate embeddings?**

Version the embedding profile, build a new index, compare retrieval on fixed cases, and switch after validation.

[CrewAI documentation](https://docs.crewai.com/en/concepts/memory)
