# Schema proposal: <feature>

Fill one block per table. Delete any row whose "needed by" cell is empty.

## Table `<name>`

Owner or producer: <the record this row belongs to>
Stable key: <provider id or natural key> with `UNIQUE (<columns>)`

| Column | Type | Null | Default | Needed by (query, write or constraint) |
|---|---|---|---|---|
| id | | no | | primary key |
| | | | | |

Indexes:

| Index | Columns or JSON path | Serves query |
|---|---|---|
| | | |

Foreign keys and delete rule:

| Column | References | ON DELETE | Why this rule |
|---|---|---|---|
| | | | |

Triggers and checks already on this table: <none, or list from migrations>

## Deferred on purpose

List what you left out (history, events, tracking fields) and the feature that would bring each back.

## Open choices for the owner

- Table shape: <option A, one table per kind> versus <option B, shared columns plus JSON>. Queries each one serves:
- Id scheme, if new:

## Existing records

- Rows already stored: migrate / leave / clean up, and how.
- Manual setup steps before deploy:
- Migration order at merge:
