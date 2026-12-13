# Contributing

1. Open an issue describing the change before large work.
2. Branch from `main`; keep each pull request to one topic.
3. Run the tests: `python -m pytest` in `ai-engine`, `./mvnw test` in `backend`, `npm run build` in `frontend`.
4. Add a test for every new audit check or guardrail rule.
5. Never commit API keys, passwords, `.env` files or crawled data from sites you do not own.

Commit messages: imperative mood, one line under 72 characters, details in the body.
