# How to choose tools

Start with the [Version 1 recommendation](technology/v1_recommendation.md) for a comparison tied to the dataset inspection task. The owner chose Django with Django Ninja in [D16](../coordination/decisions.md). The proposed supporting tools and trial host still need verification. Verify compatibility, licensing, cost and performance before relying on them. Use the wider options below when the task or evidence changes.

| Decision | Questions and candidates |
| --- | --- |
| How should the application be built? | [Application choices](technology/application.md) |
| How should it read, store and search data? | [Data and search](technology/data_and_search.md) |
| Which views need specialist tools? | [Visualization options](technology/visualization.md) |
| Where could a model improve an outcome? | [Model candidates](ai/model_candidates.md) and [evaluation](ai/evaluation.md) |
| Where could the service run? | [Deployment options](hosting/platforms.md) and [costs and limits](hosting/costs_and_limits.md) |

## A common comparison method

1. State the user task and the decision the investigation will settle. Start with the simplest approach that might work. Include an option that needs no new service where reasonable.
2. Agree on constraints that cannot be traded away, such as permissions, data location, accuracy, accessibility, transfer limits and budget. Rule out any choice that fails one.
3. Compare a short list on the same small known example, difficult case and expected scale. Include interruption and removal. Use invented or permitted material. A paid trial, deployment or download requires its own appropriate authorization.
4. Record the environment, versions, official links, review date, assumptions and observed results. Separate estimates, provider claims and measured evidence. Include the cost of maintaining and replacing the option.
5. Explain the preferred choice, its downside and the condition that would reverse it. If evidence is missing, say what measurement would settle the decision. Add agreed choices to the [decision record](../coordination/decisions.md).

## What a comparison should contain

For each contender record the task, setup effort, correctness, experience for users, slow and common cases, peak memory, bytes transferred, likely monthly cost, data rights, operational effort and exit path. Use “unknown” for missing evidence. Avoid a single score that lets excellent speed hide an unacceptable privacy risk.

An investigation that rules out a tool is useful. Stop once the decision can be made. Keep optional later tools out of the first build unless an agreed task needs them.
