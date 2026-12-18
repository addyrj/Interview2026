# Basics Q&A

## Important scenario Q&A

**Q. A document keeps growing as more readings arrive. Where should the history go?**

**A.** Keep bounded current state in the device document and store event history separately if it grows without bound. Test realistic size and query patterns.

## [1. What is MongoDB + Why NoSQL](../../mongodb-notes/01-basics/001-what-is-mongodb-why-nosql.md)

**Q. Tricky interview question**

**Q: Is MongoDB really "schema-less"? And does NoSQL mean "no SQL / no ACID"?**

**A.** Neither is fully true. MongoDB is **schema-flexible**, not schema-less: the server does not force a shape by default, but your application always has an implicit schema, and you can enforce one with `$jsonSchema` validators. NoSQL also does not mean "no ACID": since **MongoDB 4.0** multi-document ACID transactions work on replica sets (4.2 for sharded clusters), and single-document operations were always atomic. "NoSQL" just means "not the relational table model"; MongoDB even has a SQL-like query ability via BI Connector/Atlas SQL.

**Q1. What is MongoDB?**

**A.** An open-source document database that stores BSON documents in collections, offers rich queries, indexing, aggregation, replication and sharding, and does not require a fixed schema.

**Q2. What are the four types of NoSQL databases?**

**A.** Document (MongoDB, CouchDB), key-value (Redis, DynamoDB), wide-column (Cassandra, HBase) and graph (Neo4j). Each optimises a different access pattern.

**Q3. Why can MongoDB scale horizontally more easily than a classic RDBMS?**

**A.** Documents are self-contained, so related data usually lives together and needs no cross-server JOINs. Sharding splits a collection by a shard key across servers, while replica sets give redundancy and failover.

**Q4. What does "schema-flexible" mean and what is its downside?**

**A.** Documents in one collection may have different fields, so you can evolve without migrations. The downside is inconsistent data if the app is careless, so use validation rules or Mongoose schemas.

**Q5. Does MongoDB support transactions?**

**A.** Yes. Single-document writes are atomic; multi-document ACID transactions are supported on replica sets since 4.0 and on sharded clusters since 4.2, but they cost performance, so model data to need them rarely.

## [2. SQL vs NoSQL — MongoDB vs MySQL/PostgreSQL](../../mongodb-notes/01-basics/002-sql-vs-nosql-mongodb-vs-mysql-postgresql.md)

**Q. Tricky interview question**

**Q: "MongoDB is faster than SQL" - true or false?**

**A.** False as a blanket statement. Speed depends on the access pattern. Reading one embedded document avoids JOINs and is very fast; but aggregations over relational data, many-to-many joins and ad-hoc reporting are often faster and simpler in PostgreSQL. Both are fast when properly indexed and slow when not. The correct answer is "it depends on data model and queries, benchmark your workload".

**Q1. Main differences between SQL and MongoDB?**

**A.** Tables/rows/fixed schema/JOINs vs collections/documents/flexible schema/embedding. SQL uses SQL language and strict constraints; MongoDB uses a JSON query API, built-in sharding and flexible shape.

**Q2. Does MongoDB support JOINs?**

**A.** Yes, limited: the aggregation stage `$lookup` does a left outer join between collections (and `$graphLookup` for recursion). But the idiomatic way is to embed so that you need fewer joins.

**Q3. Which scales better, SQL or MongoDB?**

**A.** MongoDB has native horizontal scaling (sharding) and is simpler to distribute because documents are self-contained. SQL systems scale vertically well and can shard (Citus, Vitess) with extra effort.

**Q4. SQL ACID vs MongoDB?**

**A.** Relational databases give multi-row ACID by default. MongoDB gives atomic single-document writes always and multi-document ACID transactions since 4.0 (replica sets) / 4.2 (sharded), at some performance cost.

**Q5. When would you choose PostgreSQL over MongoDB?**

**A.** Strong relational data with many entities and constraints (finance, inventory, ERP), complex reporting with joins, and teams needing mature SQL tooling.

## [3. MongoDB Architecture (mongod, databases, collections, documents)](../../mongodb-notes/01-basics/003-mongodb-architecture-mongod-databases-collections-documents.md)

**Q. Tricky interview question**

**Q: You run `use shop` and then `show dbs`. `shop` is not listed. Why? And how do you make it appear?**

**A.** `use shop` only switches the shell's context. MongoDB creates a database **lazily**: it appears only once it has at least one collection containing data (the first write). So `db.items.insertOne({a:1})` creates both the database and the collection, and then `show dbs` lists `shop`. (Collections are also created lazily on first insert, or explicitly with `createCollection`.)

**Q1. What is `mongod` vs `mongosh` vs `mongos`?**

**A.** `mongod` is the database server process. `mongosh` is the interactive shell client. `mongos` is the query router used only in sharded clusters.

**Q2. What are the default databases?**

**A.** `admin` (users/roles, privileged commands), `local` (node-local data such as the oplog, never replicated) and `config` (sharding/session metadata). `test` is only the shell's default context, not a created database.

**Q3. What is WiredTiger?**

**A.** The default storage engine since MongoDB 3.2: document-level concurrency, compression (snappy by default), journaling and checkpoints. It uses an internal cache (about 50% of RAM minus 1 GB by default).

**Q4. What is the maximum document size, and why?**

**A.** 16 MB (`maxBsonObjectSize`) to prevent one document from hogging RAM/bandwidth. For bigger files use GridFS.

**Q5. Replica set vs sharding?**

**A.** A replica set copies the **same** data to several nodes for high availability and read scaling. Sharding **splits** data across replica sets for write/storage scale. Real clusters use both.

## [4. BSON vs JSON + Data Types](../../mongodb-notes/01-basics/004-bson-vs-json-data-types.md)

**Q. Tricky interview question**

```javascript
db.t.insertMany([{ v: 1 }, { v: "1" }, { v: 1.0 }, { v: true }])
db.t.find({ v: 1 }).count()
```

**A.** It returns **2**. `1` and `1.0` are the same numeric value (mongosh actually stores `1.0` as an int too; a true double `1.0` from a driver compares equal as well), and MongoDB compares numbers across int/long/double/decimal by value, so both match. The string `"1"` does not match (different type) and `true` does not match either (booleans are not numbers in comparisons, unlike JavaScript). Lesson: type consistency matters; use `$type` to find stray strings that should be numbers. (Output shape of the count may show a deprecation warning in mongosh; prefer `countDocuments`.)

**Q1. What is BSON and why not store plain JSON?**

**A.** BSON is a binary, typed, length-prefixed encoding of JSON-like documents. It adds types (Date, ObjectId, Decimal128, BinData), enables fast traversal, and defines sort order; plain JSON text is slower to parse and too type-poor.

**Q2. Which type for money?**

**A.** `Decimal128` (exact base-10) or an integer in the smallest unit (paise/cents) as `Long`. Never `Double`.

**Q3. Max document size and nesting depth?**

**A.** 16 MB per document; nesting up to 100 levels.

**Q4. How does a JS number get stored?**

**A.** The Node driver stores a JS number as `Int32` if it is an integer fitting in 32 bits, otherwise `Double`; to force types use `Int32`, `Long`, `Double`, `Decimal128` classes from the `bson` package.

**Q5. How do you query by type?**

**A.** `{ field: { $type: "string" } }` (or the numeric alias), and `$type` also works in aggregation to inspect a value's type.

## [5. ObjectId — structure and uses](../../mongodb-notes/01-basics/005-objectid-structure-and-uses.md)

**Q. Tricky interview question**

**Q: Two documents are inserted in the same second from the same server. Which has the larger `_id`? And can ObjectId collide across servers?**

**A.** The one inserted later: the timestamp ties, the 5-byte random part is identical (same process), and the 3-byte counter is incremented (verified: difference = 1). Across different processes the 5-byte random part differs, so collisions require the same second AND the same random value AND the same counter - practically impossible. Gotcha: ordering is only **approximately** chronological across different servers (their clocks and counters differ within the same second), so never rely on it for strict ordering. Also, `ObjectId.isValid()` can return true for any 12-character string in some driver versions, so validate carefully.

**Q1. Describe the structure of an ObjectId.**

**A.** 12 bytes = 4-byte Unix timestamp (seconds) + 5-byte random value per process + 3-byte incrementing counter; displayed as 24 hex characters.

**Q2. Who generates the ObjectId, server or client?**

**A.** The driver (client) generates it before sending the insert; if a document has no `_id`, the server will add one only if the driver did not.

**Q3. Why is ObjectId better than auto-increment in distributed systems?**

**A.** No central coordination, can be generated offline by many nodes, mostly increasing so index inserts are efficient, and not trivially guessable as `1,2,3`.

**Q4. How do you get the creation date from an ObjectId?**

**A.** `id.getTimestamp()` (returns a Date from the first 4 bytes), accurate to the second.

**Q5. Can you use something other than ObjectId for `_id`?**

**A.** Yes: any BSON type except arrays (string, number, UUID, compound object). Choose natural keys (e.g. `orderNumber`) only if unique and immutable.

## [6. Installing MongoDB + mongosh + Atlas](../../mongodb-notes/01-basics/006-installing-mongodb-mongosh-atlas.md)

**Q. Tricky interview question**

Q: You installed `mongodb-community` but typing `mongosh` says "command not found". Why?

**A.** Since MongoDB 5.0 the legacy `mongo` shell is deprecated, and `mongosh` is a **separate download/package** from the server. Installing the server does not guarantee the shell on every platform (on Homebrew you run `brew install mongosh`). `mongod` (server) and `mongosh` (client) are different binaries.

**Q1. What is the difference between `mongod` and `mongosh`?**

**A.** `mongod` is the database server daemon that stores data and serves requests. `mongosh` is a client shell (Node.js-based REPL) that connects to it. You can stop the shell without stopping the database.

**Q2. What is the default MongoDB port?**

**A.** 27017. Sharded `mongos` also uses 27017 by default; config servers use 27019 and shard servers 27018 when started with those roles.

**Q3. What is `mongodb+srv://`?**

**A.** A connection string scheme that uses a DNS SRV record to discover all cluster hosts and automatically enables TLS. Atlas uses it so you do not list every replica member manually.

**Q4. Why use Atlas instead of self-hosting?**

**A.** Managed backups, automatic failover, scaling, monitoring and security patches. Trade-off: cost and less control over the host.

**Q5. How do you verify a MongoDB connection is alive?**

**A.** `db.runCommand({ ping: 1 })` returns `{ ok: 1 }`; `db.version()` shows the server version.

## [7. MongoDB Compass + Atlas Basics](../../mongodb-notes/01-basics/007-mongodb-compass-atlas-basics.md)

**Q. Tricky interview question**

Q: In Compass a query is fast on a laptop but slow in production. Where do you look?

**A.** Open the **Explain Plan** tab on the production collection: a `COLLSCAN` with high `docsExamined` vs `nReturned` means a missing index; the laptop had a small dataset that hid the cost. Also check Atlas Performance Advisor and the Profiler for slow queries.

**Q1. What is MongoDB Compass?**

**A.** The official GUI for exploring data, running queries, building aggregations, managing indexes and viewing explain plans.

**Q2. Name three Atlas sections you must configure before an app can connect.**

**A.** Database Access (a user), Network Access (IP allow-list) and the cluster connection string.

**Q3. What does the Schema tab do?**

**A.** Samples documents and visualises field names, types and value distribution.

**Q4. What is the Atlas Performance Advisor?**

**A.** A tool that analyses slow queries and recommends indexes.

**Q5. Is Compass required to use MongoDB?**

**A.** No. It is optional; everything can be done with mongosh or drivers.

## [8. Database and Collection Commands](../../mongodb-notes/01-basics/008-database-and-collection-commands.md)

**Q. Tricky interview question**

Q: After `use blog`, `show dbs` does not list `blog`. Is it broken?

**A.** No. `use` only sets the shell's current database. MongoDB allocates the database on the first write that creates data. Same for `db.createCollection` on an otherwise empty DB: it creates the collection (and makes the DB visible) because it writes metadata/files.

**Q1. How do you create a database in MongoDB?**

**A.** You do not explicitly; `use name` then insert data. The database is created on first write.

**Q2. Difference between `drop()` and `deleteMany({})`?**

**A.** `drop()` removes the collection including indexes and metadata instantly; `deleteMany({})` removes documents one by one (oplog entries) and keeps the collection and indexes.

**Q3. When must you use `createCollection`?**

**A.** For options: capped, validator, collation, time series, clustered, or pre-creating a collection before multi-document transactions on older versions.

**Q4. What are the reserved databases?**

**A.** `admin`, `local` and `config`.

**Q5. How do you list collections programmatically?**

**A.** `db.getCollectionNames()` in mongosh, or `db.listCollections().toArray()` which includes options.

## [9. Documents — embedding and arrays basics](../../mongodb-notes/01-basics/009-documents-embedding-and-arrays-basics.md)

**Q. Tricky interview question**

Q: `{ "items.sku": "A1", "items.qty": 5 }` returns an order whose A1 item has qty 1. Why?

**A.** Without `$elemMatch`, each condition is checked independently across the array, so different elements can satisfy each. Use `$elemMatch` to require one element to satisfy all conditions.

**Q1. What is the max BSON document size?**

**A.** 16 MB. Use GridFS for larger files and reference documents for unbounded data.

**Q2. Embed or reference?**

**A.** Embed for data read together, one-to-few, and bounded size; reference for many-to-many, unbounded growth, or data updated independently.

**Q3. Is a single-document update with nested arrays atomic?**

**A.** Yes, any write to one document is atomic, including its embedded parts.

**Q4. How do you query array contains?**

**A.** `{ tags: "a" }`; for multiple values use `$all` or `$in`.

**Q5. Does field order matter in an embedded doc equality match?**

**A.** Yes. `{a:1,b:2}` is not equal to `{b:2,a:1}` in exact subdocument matching.

## [10. _id field and uniqueness](../../mongodb-notes/01-basics/010-id-field-and-uniqueness.md)

**Q. Tricky interview question**

Q: `insertMany` of 5 docs where doc 3 has a duplicate `_id`. How many are inserted?

**A.** With default `ordered: true`, docs 1 and 2 are inserted, doc 3 fails and 4, 5 are never attempted. With `ordered: false`, 1, 2, 4, 5 are inserted and only doc 3 errors.

**Q1. Can `_id` be an array?**

**A.** No. Arrays are not allowed (regex also is not allowed).

**Q2. What does an ObjectId contain?**

**A.** 4-byte timestamp (seconds), 5-byte per-process random value and 3-byte incrementing counter.

**Q3. Can you drop the `_id` index?**

**A.** No (except on capped collections created without it historically; in general no).

**Q4. Auto-increment ids in MongoDB?**

**A.** There is none built in; use ObjectId, UUID, or a counters collection with `findOneAndUpdate` + `$inc`.

**Q5. ObjectId vs UUID?**

**A.** ObjectId is 12 bytes, roughly time-ordered (index-friendly); UUID is 16 bytes, v4 is random and fragments the index more.

## [11. Capped Collections](../../mongodb-notes/01-basics/011-capped-collections.md)

**Q. Tricky interview question**

Q: You set `max: 3` and `size: 4096`. Which limit wins?

**A.** Whichever is hit first. With tiny documents `max` (3) triggers first, as shown above. With large documents, the byte `size` fills before `max`.

**Q1. What is a capped collection?**

**A.** A fixed-size, insertion-ordered collection behaving like a ring buffer.

**Q2. Capped vs TTL index?**

**A.** Capped bounds by size/count and guarantees order; TTL deletes by age but size is unbounded and order is not guaranteed.

**Q3. Can you delete documents from it?**

**A.** Officially no individual deletes (use `drop`); a standalone 8.0.4 test allowed `deleteOne`, but it is unsupported and not replicated safely on replica sets.

**Q4. What is a tailable cursor?**

**A.** A cursor that stays open on a capped collection and returns new documents as they arrive.

**Q5. Can a capped collection be sharded?**

**A.** No.

## [12. MongoDB Terminology Cheat — RDBMS to MongoDB mapping](../../mongodb-notes/01-basics/012-mongodb-terminology-cheat-rdbms-mapping.md)

**Q. Tricky interview question**

Q: Is MongoDB "schemaless"?

**A.** Not really: it is **schema-flexible**. The schema lives in your application (and optionally in collection validators). Documents in one collection may differ, but good design still plans a consistent shape.

**Q1. Map table, row, column, primary key.**

**A.** Collection, document, field, `_id`.

**Q2. SQL JOIN equivalent?**

**A.** `$lookup` stage in aggregation or embedding/referencing in schema design.

**Q3. GROUP BY equivalent?**

**A.** `$group` with accumulators like `$sum`, `$avg`.

**Q4. Foreign keys in MongoDB?**

**A.** Not enforced by the server; references are plain values and integrity is the app's job.

**Q5. ACID support?**

**A.** Single-document operations are atomic; multi-document ACID transactions are supported on replica sets and sharded clusters (since 4.0 / 4.2).
