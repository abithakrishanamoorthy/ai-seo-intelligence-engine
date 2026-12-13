# Tests

| Suite | Location | Run |
|---|---|---|
| Crawler, audit, scoring (JUnit) | `backend/src/test/java` | `cd backend && ./mvnw test` |
| AI engine and guardrails (pytest) | `ai-engine/tests` | `cd ai-engine && python -m pytest` |
| Evidence capture against a running app | `tests/capture_evidence.py` | see its docstring |

Unit tests live beside their code, as Maven and pytest expect. Results: [docs/test_results.md](../docs/test_results.md).
