# Python output questions

Predict the exact output, exception, or mutation before opening the linked solution. For identity questions, distinguish Python language guarantees from CPython implementation details.

हिंदी में · पहले output लिखें, फिर solution देखकर उसकी वजह समझाएँ।

## Defaults, identity, and aliases

Draw the objects and their references. Ask when defaults are evaluated and whether an operation mutates an existing object or binds a new one.

- [001 · Mutable default argument output](../01-output-questions/001-mutable-default-argument-output.md)
- [002 · Late binding closure in loop output](../01-output-questions/002-late-binding-closure-in-loop-output.md)
- [003 · is vs == output](../01-output-questions/003-is-vs-equals-output.md)
- [004 · Small integer caching (-5 to 256) output](../01-output-questions/004-small-integer-caching-output.md)
- [005 · List multiplication aliasing ([[0]]*3) output](../01-output-questions/005-list-multiplication-aliasing-output.md)
- [006 · Shallow copy vs deepcopy output](../01-output-questions/006-shallow-copy-vs-deepcopy-output.md)
- [007 · String immutability + interning output](../01-output-questions/007-string-immutability-interning-output.md)
- [008 · Tuple with mutable element and += output](../01-output-questions/008-tuple-mutable-element-augmented-assignment-output.md)
- [009 · += vs + on lists output](../01-output-questions/009-plus-equals-vs-plus-on-lists-output.md)
- [010 · sorted() vs list.sort() return value output](../01-output-questions/010-sorted-vs-list-sort-return-value-output.md)

## Collections, truthiness, and numeric behavior

Track equal dictionary keys, short-circuit return values, NaN, floor division, and rounding. Give a reason for each result.

- [011 · Dict ordering and update output](../01-output-questions/011-dict-ordering-and-update-output.md)
- [012 · Dict keys 1, 1.0, True collision output](../01-output-questions/012-dict-keys-1-1.0-true-collision-output.md)
- [013 · Set operations output](../01-output-questions/013-set-operations-output.md)
- [014 · bool is int (True + True) output](../01-output-questions/014-bool-is-int-true-plus-true-output.md)
- [015 · Chained comparisons output](../01-output-questions/015-chained-comparisons-output.md)
- [016 · Short-circuit and/or return values output](../01-output-questions/016-short-circuit-and-or-return-values-output.md)
- [017 · Truthy/falsy values output](../01-output-questions/017-truthy-falsy-values-output.md)
- [018 · NaN comparison output](../01-output-questions/018-nan-comparison-output.md)
- [019 · Float precision (0.1 + 0.2) output](../01-output-questions/019-float-precision-0-1-plus-0-2-output.md)
- [020 · Integer division and modulo with negatives output](../01-output-questions/020-integer-division-and-modulo-with-negatives-output.md)
- [021 · round() banker's rounding output](../01-output-questions/021-round-bankers-rounding-output.md)

## Slices, comprehensions, and generators

Separate iterator creation from iteration. Track what each generator call consumes and what remains afterward.

- [022 · String multiplication and slicing output](../01-output-questions/022-string-multiplication-and-slicing-output.md)
- [023 · Slicing out of range output](../01-output-questions/023-slicing-out-of-range-output.md)
- [024 · List comprehension variable scope output](../01-output-questions/024-list-comprehension-variable-scope-output.md)
- [025 · Generator exhaustion output](../01-output-questions/025-generator-exhaustion-output.md)
- [026 · Generator expression laziness output](../01-output-questions/026-generator-expression-laziness-output.md)
- [027 · yield and send() output](../01-output-questions/027-yield-and-send-output.md)

## Classes, lookup, and decorators

Follow instance and class attribute lookup, then trace the method resolution order. For decorators, distinguish application order from call order.

- [028 · Class vs instance variable output](../01-output-questions/028-class-vs-instance-variable-output.md)
- [029 · Class attribute mutation via instance output](../01-output-questions/029-class-attribute-mutation-via-instance-output.md)
- [030 · __init__ vs __new__ call order output](../01-output-questions/030-init-vs-new-call-order-output.md)
- [031 · Inheritance and super() output](../01-output-questions/031-inheritance-and-super-output.md)
- [032 · Diamond problem MRO output](../01-output-questions/032-diamond-problem-mro-output.md)
- [033 · Multiple inheritance super() chain output](../01-output-questions/033-multiple-inheritance-super-chain-output.md)
- [034 · __eq__ without __hash__ output](../01-output-questions/034-eq-without-hash-output.md)
- [035 · __repr__ vs __str__ output](../01-output-questions/035-repr-vs-str-output.md)
- [036 · Property setter output](../01-output-questions/036-property-setter-output.md)
- [037 · @staticmethod vs @classmethod output](../01-output-questions/037-staticmethod-vs-classmethod-output.md)
- [038 · Decorator stacking order output](../01-output-questions/038-decorator-stacking-order-output.md)
- [039 · Decorator without functools.wraps output](../01-output-questions/039-decorator-without-functools-wraps-output.md)

## Scope, exceptions, unpacking, and loop control

Trace the binding selected by each variable read and write. For control flow, account for cleanup and whether a loop exits through break.

- [040 · global vs nonlocal output](../01-output-questions/040-global-vs-nonlocal-output.md)
- [041 · LEGB scope output](../01-output-questions/041-legb-scope-output.md)
- [042 · try/except/else/finally order output](../01-output-questions/042-try-except-else-finally-order-output.md)
- [043 · finally overriding return output](../01-output-questions/043-finally-overriding-return-output.md)
- [044 · Exception chaining (raise from) output](../01-output-questions/044-exception-chaining-raise-from-output.md)
- [045 · with statement and __exit__ suppression output](../01-output-questions/045-with-statement-exit-suppression-output.md)
- [046 · *args/**kwargs unpacking output](../01-output-questions/046-args-kwargs-unpacking-output.md)
- [047 · zip with unequal lengths output](../01-output-questions/047-zip-unequal-lengths-output.md)
- [048 · enumerate and reversed output](../01-output-questions/048-enumerate-and-reversed-output.md)
- [049 · any/all with empty iterables output](../01-output-questions/049-any-all-empty-iterables-output.md)
- [050 · for/while else clause output](../01-output-questions/050-for-while-else-clause-output.md)
