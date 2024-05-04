# prompt-crawling-poc

- set up a local neo4j instance and make sure to set up your connection to it
- make sure you have an openai account and put your api key in your environment variables so you can call gp4
- run `initializedb.py` to get the seed data in place
- you can view the same data via the neo4j browser client `http://localhost:7474/browser/`
![Screenshot](screenshot.png)

- you can mess around the prompt crawler using `initial.ipynb` it uses methods from `dynamics.py`

## notes

its still pretty messy since the LLM responses are non-determinstic and poorly formatted but the core concept is proven out. you can use the neo4j database as the "state" and then write "local" dynamics which update the game type nodes locally including populating their neighborhood with platforms, attributes and other games. the newly added games can iteratively be updated using the same local methods and everything becomes interlinked.

Its very finicky so its probably not worth worrying about making the prompts better until the we sort out tools for coercing results into the right shape -- eg, extracting and formatting lists from responses. Another key step would be to make much more modular code where the querying, prompting, processing prompts into desired structures then writing back to the db are clearly seperated.
