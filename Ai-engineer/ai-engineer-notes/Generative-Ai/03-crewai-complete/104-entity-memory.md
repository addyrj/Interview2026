# 104. Entity Memory

**हिंदी में — किसी entity से जुड़े facts**

हर customer और product को stable ID से पहचानें।

## How it works

Entity memory associates facts with identifiable entities. Use canonical IDs and constrain lookup by tenant and entity type.

## Tariff Agent example

Two traders share the name Atlas. Resolve each to its customer ID before retrieving shipment context.

## Interview question

**How do you handle an ambiguous entity?**

Ask for disambiguation or use trusted identifiers. Test lookalike names and verify that a match cannot cross tenant scope.

[CrewAI documentation](https://docs.crewai.com/en/concepts/memory)
