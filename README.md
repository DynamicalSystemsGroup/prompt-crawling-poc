# prompt-crawling-poc

You need [Docker](https://docs.docker.com/get-docker/), [uv](https://docs.astral.sh/uv/) and an OpenAI account.

- copy `.env.example` to `.env` (git ignores it) and fill in both values:
  - `NEO4J_PASSWORD`: pick one, at least 8 characters. The database is created with it
  - `OPENAI_API_KEY`: calls are made to `gpt-5.6-sol` and cost money
- start a local neo4j, reachable only from your machine: `docker compose up -d --wait`
- put the seed data in place: `uv run --env-file .env initializedb.py`. **This wipes everything already in that database**
- you can view the data via the neo4j browser client `http://localhost:7474/browser/` (user `neo4j`, your password)
![Screenshot](screenshot.png)

- mess around with the prompt crawler: `uv run --env-file .env jupyter notebook initial.ipynb`. It uses methods from `dynamics.py`
  - `update_game_attributes`, `update_game_platforms` and `update_game_influences` update one game, with one model call each
  - `crawl_and_update` does all three, then moves on to the games that influenced it. With the defaults that is up to 40 games and 120 model calls

## without an OpenAI key

`emulated_openai.py` stands in for the OpenAI API and answers with a few canned lists, made up for testing. Nothing leaves your machine and nothing is charged. It writes to the same database, so run `initializedb.py` again before using the real model.

- in one terminal: `uv run emulated_openai.py`
- in another: `OPENAI_API_KEY=emulated OPENAI_BASE_URL=http://127.0.0.1:8765/v1 uv run --env-file .env jupyter notebook initial.ipynb`

## tests

The tests use the emulated API and a second, throwaway neo4j, so they never touch your data.

- `docker compose --profile test up -d --wait neo4j-test`
- `uv run --env-file .env pytest`

## starting over

The password is fixed when the database is first created. To start over with a new one, `docker compose down -v` deletes the database.

## notes from may 2024

its still pretty messy since the LLM responses are non-determinstic and poorly formatted but the core concept is proven out. you can use the neo4j database as the "state" and then write "local" dynamics which update the game type nodes locally including populating their neighborhood with platforms, attributes and other games. the newly added games can iteratively be updated using the same local methods and everything becomes interlinked.

Its very finicky so its probably not worth worrying about making the prompts better until the we sort out tools for coercing results into the right shape -- eg, extracting and formatting lists from responses. Another key step would be to make much more modular code where the querying, prompting, processing prompts into desired structures then writing back to the db are clearly seperated.
