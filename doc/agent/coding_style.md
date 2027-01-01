# Coding style

Follow these rules in the [Version 1 technical plan](../research/technology/v1_recommendation.md). Use Python type annotations for Django and Django Ninja. Use strict TypeScript in the browser. Keep the same field names and units on both sides.

- In Python, declare local variables and collection elements explicitly. Validate external data before constructing a typed response. Distinguish absent values from empty strings and zero.
- In TypeScript, declare parameter, return, field and local types. Mark unknown inputs as `unknown` and validate before use. Model loading, partial data, success and failure separately.
- Use `snake_case` in both languages. Keep names required by frameworks, including capitalized React component names, React event properties and Django settings, at their boundaries.

## Names and types

- Use `snake_case` for project identifiers, variables, functions, fields, modules, filenames and project-owned data keys. Use descriptive names such as `preview_row_count`, `duration_ms` and `is_sampled`.
- Preserve a name required by a language, framework or external data source at its boundary. Document the requirement and translate to project names in one place. Preserve original dataset column names for users.
- Declare the data type of every parameter, return value, local variable, constant, field and collection element. Include key types, nested records, empty returns, asynchronous results and possible absence. Use an explicit declaration wherever the language supports it. Document types at the narrowest supported boundary elsewhere.
- Model the allowed states. Distinguish zero, missing, unavailable and still loading. Avoid untyped containers and unchecked conversions. Validate data from files, services, settings and model outputs before using it.
- State units and valid ranges. A count is a nonnegative integer. A percentage has a defined base. A timestamp has a time zone. An identifier can contain leading zeros.

## Structure for review

1. Separate reading external data, validating it, computing a result and presenting it. A calculation should be understandable without a network or screen.
2. Give each function one clear responsibility and a typed result. Prefer visible inputs over hidden global state. Pass limits and settings to the code that uses them.
3. Keep rules such as counting missing labels in one place. Tables, charts and exports must agree on the calculation. Introduce a shared abstraction when real uses need the same behavior.
4. Keep external access bounded. Set time and size limits, support cancellation and release resources on every exit. Follow the [exception rules](exceptions.md).
5. Explain decisions, surprising limits and tradeoffs in comments. Remove dead code, stale comments and unused dependencies in the area you change. Keep unrelated refactors separate.

## A review example

A summary of missing labels could carry `preview_row_count` as an integer, `missing_label_count` as an integer, `missing_label_fraction` as a decimal or absent, and `selection_method` as a defined choice. For zero rows the fraction is absent. For seven missing in 100 the fraction is 0.07. Only presentation converts it to 7%.

Before merging, a reviewer should be able to trace each field to an input, understand its type, identify failures and predict the result without guessing hidden behavior.
