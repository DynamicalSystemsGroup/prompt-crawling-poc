"""
Not part of the 2024 work. Runs the restored code against a real neo4j and the emulated OpenAI API.

    docker compose --profile test up -d --wait neo4j-test
    uv run --env-file .env pytest exhibit

Every test wipes the database it uses, so these only ever use neo4j-test on port 7688.
"""
import json
import os
import threading

os.environ["NEO4J_URI"] = "bolt://localhost:7688"
os.environ["OPENAI_API_KEY"] = "emulated"

import openai
import pytest

import emulated_openai
import initializedb

server = emulated_openai.make_server(port=0)
os.environ["OPENAI_BASE_URL"] = f"http://127.0.0.1:{server.server_port}/v1"
threading.Thread(target=server.serve_forever, daemon=True).start()

import dynamics

ELDEN_RING = "game:elden_ring"

def query(cypher, **parameters):
    return dynamics.neo4j_conn.graph.run(cypher, **parameters).data()

def names(label):
    return sorted(row["name"] for row in query(f"MATCH (n:{label}) RETURN n.name AS name"))

def snapshot():
    return query("MATCH (n) OPTIONAL MATCH (n)-[r]->(m) RETURN labels(n)[0] AS l, n.name AS n, type(r) AS r, m.name AS m ORDER BY l, n, r, m")

def visited(output):
    return [line.split()[-1] for line in output.splitlines() if line.startswith("--- hop")]

@pytest.fixture(autouse=True)
def fresh_state():
    initializedb.initialize()
    server.requests.clear()
    server.out_of_credits_after = None
    server.reply = lambda prompt: json.dumps({"names": emulated_openai.canned_names(prompt)})

def test_three_steps_update_elden_ring():
    dynamics.update_game_attributes(ELDEN_RING)
    dynamics.update_game_platforms(ELDEN_RING)
    dynamics.update_game_influences(ELDEN_RING)
    assert "Player's Choice" in names("Attribute")
    assert names("Platform").count("PlayStation 5") == 1
    assert names("Game") == ["Bloodborne", "Dark Souls", "Elden Ring", "Sekiro", "The Legend of Zelda: Breath of the Wild"]

def test_same_title_is_one_game_and_never_its_own_influence():
    server.reply = lambda prompt: json.dumps({"names": ["Demon's Souls", " demon\u2019s souls ", "Elden Ring", "", "!?"]})
    dynamics.update_game_influences(ELDEN_RING)
    assert names("Game") == ["Demon's Souls", "Elden Ring"]
    assert query("MATCH (g:Game)-[:INFLUENCED_BY]->(g) RETURN g") == []

def test_other_spellings_of_a_known_name_are_not_added():
    attributes, platforms = names("Attribute"), names("Platform")
    server.reply = lambda prompt: json.dumps({"names": ["Single-player", "OPEN WORLD", "dark-fantasy"]})
    dynamics.update_game_attributes(ELDEN_RING)
    assert names("Attribute") == attributes
    server.reply = lambda prompt: json.dumps({"names": ["PC", "Windows PC", "Microsoft Windows", "SteamOS", "Xbox Series X|S"]})
    dynamics.update_game_platforms(ELDEN_RING)
    assert names("Platform") == platforms

def test_first_spelling_of_a_new_name_wins():
    server.reply = lambda prompt: json.dumps({"names": ["Puzzle solving", "Puzzle-Solving", "C++"]})
    dynamics.update_game_attributes(ELDEN_RING)
    assert [name for name in names("Attribute") if name[:2] in ("Pu", "C+")] == ["C++", "Puzzle solving"]

@pytest.mark.parametrize("reply", ["Sure! Here is the attributes list: PVP, Stealth", None, "", "{}", "[]", '{"names": "PVP"}', '{"names": [1]}'])
def test_reply_that_is_not_a_list_stores_nothing(reply, capsys):
    before = snapshot()
    server.reply = lambda prompt: reply
    dynamics.update_game_record(ELDEN_RING)
    assert snapshot() == before
    assert capsys.readouterr().out.count("Ignored a reply") == 3

def test_crawl_follows_influences_and_updates_each_game_once(capsys):
    dynamics.crawl_and_update(ELDEN_RING)
    assert visited(capsys.readouterr().out) == [
        ELDEN_RING,
        "game:dark_souls", "game:bloodborne", "game:the_legend_of_zelda_breath_of_the_wild",
        "game:demon_s_souls", "game:ico", "game:the_legend_of_zelda",
        "game:king_s_field",
    ]  # not Sekiro: it is Elden Ring's fourth influence

def test_crawl_again_changes_nothing():
    dynamics.crawl_and_update(ELDEN_RING)
    before = snapshot()
    dynamics.crawl_and_update(ELDEN_RING)
    assert snapshot() == before

def test_default_crawl_is_at_most_40_games_and_120_calls(capsys):
    counter = iter(range(10_000))
    def reply(prompt):
        new = [f"Game {next(counter)}" for _ in range(5)] if "influenced the creation" in prompt else ["X"]
        return json.dumps({"names": new})
    server.reply = reply
    dynamics.crawl_and_update(ELDEN_RING)
    assert len(visited(capsys.readouterr().out)) == 40
    assert len(server.requests) == 120

def test_one_ring_further_asks_only_about_games_at_the_edge(capsys):
    dynamics.crawl_and_update(ELDEN_RING)
    asked = set(visited(capsys.readouterr().out))
    dynamics.one_ring_further()
    edge = [line.split()[-1] for line in capsys.readouterr().out.splitlines() if line.startswith("--- edge")]
    assert "game:sekiro" in edge  # named, but not followed by the crawl
    # Games the crawl asked about come up again only if they got no influences
    assert all(not query("MATCH (g:Game {id: $id})-[:INFLUENCED_BY]->(x) RETURN x", id=i) for i in asked & set(edge))

def test_one_ring_further_stops_at_the_limit():
    dynamics.update_game_influences(ELDEN_RING)
    server.requests.clear()
    dynamics.one_ring_further(max_games=2)
    assert len(server.requests) == 6

def test_running_out_of_credits_stops_the_crawl_and_it_can_be_rerun():
    server.out_of_credits_after = 7
    with pytest.raises(openai.RateLimitError):
        dynamics.crawl_and_update(ELDEN_RING)
    server.out_of_credits_after = None
    dynamics.crawl_and_update(ELDEN_RING)
    interrupted = snapshot()
    initializedb.initialize()
    dynamics.crawl_and_update(ELDEN_RING)
    assert interrupted == snapshot()
