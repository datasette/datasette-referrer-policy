from datasette.app import Datasette
import pytest


@pytest.mark.asyncio
async def test_plugin_is_installed():
    datasette = Datasette(memory=True)
    response = await datasette.client.get("/-/plugins.json")
    assert response.status_code == 200
    installed_plugins = {p["name"] for p in response.json()}
    assert "datasette-referrer-policy" in installed_plugins


@pytest.mark.asyncio
async def test_default_referrer_policy_header():
    datasette = Datasette(memory=True)
    response = await datasette.client.get("/_memory")
    assert response.status_code == 200
    assert (
        response.headers["referrer-policy"]
        == "strict-origin-when-cross-origin"
    )


@pytest.mark.asyncio
async def test_custom_referrer_policy_header():
    datasette = Datasette(
        memory=True,
        metadata={
            "plugins": {
                "datasette-referrer-policy": {
                    "policy": "same-origin",
                }
            }
        },
    )
    response = await datasette.client.get("/_memory")
    assert response.status_code == 200
    assert response.headers["referrer-policy"] == "same-origin"
