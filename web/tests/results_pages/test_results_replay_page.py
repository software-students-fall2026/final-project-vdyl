import json
import re


def frames_from(response):
    found = re.search(
        r'id="replay-data" type="application/json">(.*?)</script>',
        response.get_data(as_text=True),
        re.S,
    )
    return json.loads(found.group(1))


def test_replay_pages(client, league):
    first = client.get(f"/matches/{league['m1']}/hands/1")
    assert first.status_code == 200
    assert frames_from(first)[-1]["text"] == "Bluff wins 30 after everyone else folded"
    assert f"/matches/{league['m1']}/hands/2" in first.get_data(as_text=True)

    second = client.get(f"/matches/{league['m1']}/hands/2")
    assert frames_from(second)[-1]["text"] == "Ace wins 580 with three of a kind"
    assert f"/matches/{league['m1']}/hands/1" in second.get_data(as_text=True)


def test_replay_uses_starting_stack_setting(client, league):
    client.application.config["STARTING_STACK"] = 500
    frames = frames_from(client.get(f"/matches/{league['m1']}/hands/1"))
    assert [s["stack"] for s in frames[0]["seats"]] == [500, 500]


def test_replay_missing_hand_and_script(client, league):
    assert client.get(f"/matches/{league['m1']}/hands/9").status_code == 404
    response = client.get("/results-static/replay.js")
    assert response.status_code == 200
    response.close()


def test_replay_has_autoplay(client, league):
    page = client.get(f"/matches/{league['m1']}/hands/1")
    assert 'id="replay-play"' in page.get_data(as_text=True)
    script = client.get("/results-static/replay.js")
    assert b"setInterval" in script.data
    script.close()


def test_replay_page_has_player_controls(client, league):
    text = client.get(f"/matches/{league['m1']}/hands/2").get_data(as_text=True)
    for element in ("replay-play", "replay-progress", "replay-log"):
        assert f'id="{element}"' in text
    assert "replay.css" in text


def test_replay_styles_are_served(client):
    response = client.get("/results-static/replay.css")
    assert response.status_code == 200
    response.close()
