"""Config flow and sensors for Switzerland, with ElCom and AIL's tariff file mocked."""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from pytest_homeassistant.common import (
    MockConfigEntry,
    async_fire_time_changed,
)
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.corrente.const import DOMAIN
from custom_components.corrente.core.elcom import LINDAS_ENDPOINT
from custom_components.corrente.core.switzerland import SWISS_TZ, SWISS_VAT, by_time_of_day

FIXTURES = Path(__file__).parent / "fixtures" / "ch"
AIL_URL = "https://api-ail.prod01.apimanagement.eu20.hana.ondemand.com/prd/tariffs_2027"
# The fixtures are AIL's 2027 tariffs: run these tests on a Wednesday in 2027.
WEDNESDAY_10AM = datetime(2027, 3, 10, 10, 0, tzinfo=SWISS_TZ)

AIL_DAY_NIGHT = {
    "country": "ch",
    "municipality": 5192,
    "municipality_name": "Lugano",
    "operator_id": "31",
    "operator_name": "Aziende Industriali di Lugano (AIL) SA",
    "tariff_url": AIL_URL,
    "electricity_tariff": "Casa & PMI giorno-notte-electricity",
    "grid_tariff": "Casa & PMI giorno-notte-grid7",
    "regional_tariff": "Casa & PMI giorno-notte-regional_fees",
    "canton": "TI",
}


def _suggestions(result) -> dict:
    """What a form shows filled in: defaults and suggested values."""
    shown = {}
    for key in result["data_schema"].schema:
        if (key.description or {}).get("suggested_value") is not None:
            shown[str(key)] = key.description["suggested_value"]
        elif callable(key.default):
            shown[str(key)] = key.default()
    return shown


@pytest.fixture
def mock_ch(aioclient_mock: AiohttpClientMocker) -> AiohttpClientMocker:
    aioclient_mock.post(
        LINDAS_ENDPOINT, text=(FIXTURES / "lindas-lugano-2027.json").read_text("utf-8")
    )
    aioclient_mock.get(AIL_URL, content=(FIXTURES / "ail-2027.json").read_bytes())
    return aioclient_mock


async def test_flow_lugano(
    hass: HomeAssistant, mock_ch: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(WEDNESDAY_10AM)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"country": "ch"})
    assert result["step_id"] == "ch_search"

    # One municipality, one operator: straight to the tariff choice.
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"municipality": "Lugano"}
    )
    assert result["step_id"] == "ch_tariff"
    options = result["data_schema"].schema["electricity_tariff"].config["options"]
    names = [option["value"] for option in options]
    assert "Casa & PMI giorno-notte-electricity" in names

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"electricity_tariff": "Casa & PMI giorno-notte-electricity"}
    )
    assert result["step_id"] == "ch_grid"
    # The matching grid tariff and regional fees are suggested.
    defaults = _suggestions(result)
    assert defaults["grid_tariff"] == "Casa & PMI giorno-notte-grid7"
    assert defaults["regional_tariff"] == ["Casa & PMI giorno-notte-regional_fees"]

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            "grid_tariff": "Casa & PMI giorno-notte-grid7",
            "regional_tariff": ["Casa & PMI giorno-notte-regional_fees"],
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Corrente Lugano"
    # Entries made before 0.2.2 (AIL_DAY_NIGHT, used by the other tests) keep one name.
    assert result["data"] == {
        **AIL_DAY_NIGHT,
        "regional_tariff": ["Casa & PMI giorno-notte-regional_fees"],
    }


async def test_flow_unknown_municipality(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.post(LINDAS_ENDPOINT, json={"results": {"bindings": []}})
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"country": "ch"})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"municipality": "Atlantide"}
    )
    assert result["step_id"] == "ch_search"
    assert result["errors"] == {"municipality": "no_match"}


async def test_flow_asks_for_link_when_file_is_unreadable(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(WEDNESDAY_10AM)
    aioclient_mock.post(
        LINDAS_ENDPOINT, text=(FIXTURES / "lindas-lugano-2027.json").read_text("utf-8")
    )
    aioclient_mock.get(AIL_URL, status=404)
    good_url = "https://example.ch/ail.json"
    aioclient_mock.get(good_url, content=(FIXTURES / "ail-2027.json").read_bytes())
    aioclient_mock.get("https://example.ch/page", text="<html></html>")

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"country": "ch"})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"municipality": "Lugano"}
    )
    assert result["step_id"] == "ch_url"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"tariff_url": "https://example.ch/page"}
    )
    assert result["errors"] == {"tariff_url": "invalid_file"}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"tariff_url": good_url}
    )
    assert result["step_id"] == "ch_tariff"


async def test_swiss_sensors(
    hass: HomeAssistant, mock_ch: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(WEDNESDAY_10AM)
    entry = MockConfigEntry(domain=DOMAIN, title="Corrente — AIL", data=AIL_DAY_NIGHT)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED

    registry = er.async_get(hass)

    def state(key: str):
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_{key}")
        return hass.states.get(entity_id)

    high = (0.0975 + 0.068 + 0.0102 + 0.012 + 0.0285) * (1 + SWISS_VAT)
    low = (0.086 + 0.061 + 0.0102 + 0.012 + 0.0285) * (1 + SWISS_VAT)
    assert float(state("price").state) == pytest.approx(high, abs=1e-5)
    assert state("price").attributes["grid_tariff"] == "Casa & PMI giorno-notte-grid7"
    assert state("price").attributes["federal_charges_checked_with_elcom"] is True
    assert state("price").attributes["unit_of_measurement"] == "CHF/kWh"
    assert state("period").state == "high"
    assert float(state("next_price").state) == pytest.approx(low, abs=1e-5)
    next_change = datetime.fromisoformat(state("next_price_change").state)
    assert next_change == datetime(2027, 3, 10, 22, 0, tzinfo=SWISS_TZ)
    assert float(state("monthly_fixed").state) == pytest.approx(8.55 * (1 + SWISS_VAT), abs=0.01)

    best = state("best_start")
    assert datetime.fromisoformat(best.state) == datetime(2027, 3, 10, 22, 0, tzinfo=SWISS_TZ)
    assert best.attributes["average_price"] == pytest.approx(low, abs=1e-5)
    schedule = state("price").attributes["schedule"]
    assert schedule[0]["price"] == pytest.approx(high, abs=1e-5)
    assert schedule[1]["price"] == pytest.approx(low, abs=1e-5)

    # At 22:00 the sensors switch to the low tariff on their own.
    freezer.move_to(datetime(2027, 3, 10, 22, 0, tzinfo=SWISS_TZ))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert state("period").state == "low"
    assert float(state("price").state) == pytest.approx(low, abs=1e-5)

    freezer.tick(timedelta(minutes=1))
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_swiss_setup_retries_when_file_is_down(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(WEDNESDAY_10AM)
    aioclient_mock.get(AIL_URL, status=500)
    entry = MockConfigEntry(domain=DOMAIN, data=AIL_DAY_NIGHT)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_swiss_options_change_tariff(
    hass: HomeAssistant, mock_ch: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(WEDNESDAY_10AM)
    entry = MockConfigEntry(domain=DOMAIN, data=AIL_DAY_NIGHT)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "contract"}
    )
    assert result["step_id"] == "ch_tariff"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"electricity_tariff": "Casa & PMI 24h-electricity"}
    )
    assert result["step_id"] == "ch_grid"
    defaults = _suggestions(result)
    assert defaults["grid_tariff"] == "Casa & PMI 24h-grid7"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            "grid_tariff": "Casa & PMI 24h-grid7",
            "regional_tariff": ["Casa & PMI 24h-regional_fees"],
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()

    # The entry reloads with the flat tariff: no more high/low periods.
    entity_id = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_period")
    assert hass.states.get(entity_id).state == "single"


async def test_new_year_follows_the_new_file(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    """On 1 January the stored 2027 file has no valid tariff: ElCom gives the 2028 link."""
    freezer.move_to(datetime(2028, 1, 5, 10, 0, tzinfo=SWISS_TZ))
    url_2028 = "https://example.ch/tariffs_2028"
    document_2028 = (
        (FIXTURES / "ail-2027.json")
        .read_text("utf-8")
        .replace("2027-01-01", "2028-01-01")
        .replace("2027-12-31", "2028-12-31")
    )
    lindas_2028 = (
        (FIXTURES / "lindas-lugano-2027.json").read_text("utf-8").replace(AIL_URL, url_2028)
    )
    aioclient_mock.get(AIL_URL, content=(FIXTURES / "ail-2027.json").read_bytes())
    aioclient_mock.post(LINDAS_ENDPOINT, text=lindas_2028)
    aioclient_mock.get(url_2028, text=document_2028)

    entry = MockConfigEntry(domain=DOMAIN, data=AIL_DAY_NIGHT)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    assert entry.runtime_data.switzerland.data.source_url == url_2028


async def test_new_year_is_read_ahead(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    """On 31 December tomorrow's hours already have the new year's prices, and at midnight
    they apply at once, even if the operator's site and ElCom do not answer."""
    freezer.move_to(datetime(2027, 12, 31, 10, 0, tzinfo=SWISS_TZ))
    url_2028 = "https://example.ch/tariffs_2028"
    document = json.loads((FIXTURES / "ail-2027.json").read_text("utf-8"))
    for tariff in document["tariffs"]:
        tariff["startDate"], tariff["endDate"] = "2028-01-01", "2028-12-31"
        if tariff["tariffName"] == AIL_DAY_NIGHT["electricity_tariff"]:
            for window in tariff["prices"]["energy"]:
                window["price"] += 0.1
    lindas = (FIXTURES / "lindas-lugano-2027.json").read_text("utf-8")
    aioclient_mock.get(AIL_URL, content=(FIXTURES / "ail-2027.json").read_bytes())
    aioclient_mock.post(LINDAS_ENDPOINT, text=lindas.replace(AIL_URL, url_2028))
    aioclient_mock.get(url_2028, text=json.dumps(document))
    entry = MockConfigEntry(domain=DOMAIN, data=AIL_DAY_NIGHT)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    coordinator = entry.runtime_data.switzerland
    assert coordinator.data.source_url == AIL_URL
    contract = coordinator.data.contract
    before = contract.price_at(datetime(2027, 12, 31, 12, 0, tzinfo=SWISS_TZ))[0]
    after = contract.price_at(datetime(2028, 1, 3, 12, 0, tzinfo=SWISS_TZ))[0]
    assert after == pytest.approx(before + 0.1 * (1 + SWISS_VAT), abs=0.001)
    # High and low are told apart within the year, not against next year's prices.
    assert contract.period_at(datetime(2027, 12, 31, 12, 0, tzinfo=SWISS_TZ)) == "high"

    aioclient_mock.clear_requests()
    aioclient_mock.get(AIL_URL, status=503)
    aioclient_mock.get(url_2028, status=503)
    aioclient_mock.post(LINDAS_ENDPOINT, status=503)
    midnight = datetime(2028, 1, 1, 0, 1, tzinfo=SWISS_TZ)
    freezer.move_to(midnight)
    async_fire_time_changed(hass, midnight)
    await hass.async_block_till_done()
    price = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_price")
    assert float(hass.states.get(price).state) == pytest.approx(contract.price_at(midnight)[0])
    # In the first minute Corrente refreshes by itself, from the file read ahead.
    first_minute = midnight + timedelta(minutes=1)
    freezer.move_to(first_minute)
    async_fire_time_changed(hass, first_minute)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert coordinator.last_update_success
    assert coordinator.data.source_url == url_2028
    assert coordinator.data.contract.price_at(midnight) == contract.price_at(midnight)


async def test_replaced_tariff_keeps_its_shape_after_a_restart(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    """The operator renames its day/night tariff while a single price has a closer name:
    Corrente remembers that the chosen one was day/night, also if it restarts later."""
    freezer.move_to(datetime(2027, 12, 1, 10, 0, tzinfo=SWISS_TZ))
    url_2028 = "https://example.ch/tariffs_2028"
    chosen = AIL_DAY_NIGHT["electricity_tariff"]
    document = json.loads((FIXTURES / "ail-2027.json").read_text("utf-8"))
    flat = next(
        t
        for t in document["tariffs"]
        if t["tariffType"] == "electricity" and "24h" in t["tariffName"]
    )
    for tariff in document["tariffs"]:
        tariff["startDate"], tariff["endDate"] = "2028-01-01", "2028-12-31"
        if tariff["tariffName"] == chosen:
            tariff["tariffName"] = "HT/NT"
    flat["tariffName"] = f"{chosen} neu"
    lindas = (FIXTURES / "lindas-lugano-2027.json").read_text("utf-8")
    aioclient_mock.get(AIL_URL, content=(FIXTURES / "ail-2027.json").read_bytes())
    aioclient_mock.post(LINDAS_ENDPOINT, text=lindas.replace(AIL_URL, url_2028))
    aioclient_mock.get(url_2028, text=json.dumps(document))
    entry = MockConfigEntry(domain=DOMAIN, data=AIL_DAY_NIGHT)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.runtime_data.switzerland.data.contract.electricity.name == chosen

    freezer.move_to(datetime(2028, 1, 5, 10, 0, tzinfo=SWISS_TZ))
    for _ in range(2):  # the second restart finds only the new file on disk
        assert await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
        contract = entry.runtime_data.switzerland.data.contract
        assert contract.electricity.name != flat["tariffName"]
        assert by_time_of_day(contract.electricity)


async def test_new_year_without_new_file_raises_a_repair(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    """On 1 January the operator's file and ElCom's link still hold last year's tariffs
    (Winterthur and AGE in October 2026): the sensors wait and Repairs says why."""
    freezer.move_to(datetime(2028, 1, 5, 10, 0, tzinfo=SWISS_TZ))
    aioclient_mock.get(AIL_URL, content=(FIXTURES / "ail-2027.json").read_bytes())
    aioclient_mock.post(
        LINDAS_ENDPOINT, text=(FIXTURES / "lindas-lugano-2027.json").read_text("utf-8")
    )
    entry = MockConfigEntry(domain=DOMAIN, data=AIL_DAY_NIGHT)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.SETUP_RETRY
    issue_id = f"no_tariffs_in_force_{entry.entry_id}"
    issue = ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    assert issue is not None
    assert issue.translation_placeholders == {
        "operator": "Aziende Industriali di Lugano (AIL) SA",
        "date": "2028-01-05",
    }

    # The operator publishes the new year's file at the same address.
    aioclient_mock.clear_requests()
    aioclient_mock.post(
        LINDAS_ENDPOINT, text=(FIXTURES / "lindas-lugano-2027.json").read_text("utf-8")
    )
    aioclient_mock.get(
        AIL_URL,
        text=(FIXTURES / "ail-2027.json")
        .read_text("utf-8")
        .replace("2027-01-01", "2028-01-01")
        .replace("2027-12-31", "2028-12-31"),
    )
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None


async def test_tariff_gone_in_the_new_year_asks_the_user(
    hass: HomeAssistant, mock_ch: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    """The chosen tariff is not in the new file: the closest one is used and Repairs asks
    to check it, until the user chooses again (37 of 270 household tariffs in 2027)."""
    freezer.move_to(WEDNESDAY_10AM)
    old = {
        **AIL_DAY_NIGHT,
        "electricity_tariff": "Casa giorno-notte vecchia-electricity",
        "grid_tariff": "Casa giorno-notte vecchia-grid7",
    }
    entry = MockConfigEntry(domain=DOMAIN, data=old)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    issue_id = f"tariff_renamed_{entry.entry_id}"
    issue = ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    assert issue is not None
    contract = entry.runtime_data.switzerland.data.contract
    assert issue.translation_placeholders["changes"].splitlines() == [
        f"- {old['electricity_tariff']} → **{contract.electricity.name}**",
        f"- {old['grid_tariff']} → **{contract.grid.name}**",
    ]

    # The options open on the tariff used meanwhile; saving a choice ends the notice.
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "contract"}
    )
    assert result["step_id"] == "ch_tariff"
    assert _suggestions(result)["electricity_tariff"] == contract.electricity.name
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"electricity_tariff": AIL_DAY_NIGHT["electricity_tariff"]}
    )
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], _suggestions(result)
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None


async def test_tariff_that_cannot_be_calculated(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    """The file has two prices for the same hours (Merenschwand 2027): Repairs says why there
    are no prices, and the options offer the other tariffs although nothing is running."""
    freezer.move_to(WEDNESDAY_10AM)
    document = json.loads((FIXTURES / "ail-2027.json").read_text("utf-8"))
    broken = AIL_DAY_NIGHT["electricity_tariff"]
    for tariff in document["tariffs"]:
        if tariff["tariffName"] == broken:
            windows = tariff["prices"]["energy"]
            windows.extend([{**window, "price": window["price"] + 0.05} for window in windows])
    aioclient_mock.post(
        LINDAS_ENDPOINT, text=(FIXTURES / "lindas-lugano-2027.json").read_text("utf-8")
    )
    aioclient_mock.get(AIL_URL, text=json.dumps(document))
    entry = MockConfigEntry(domain=DOMAIN, data=AIL_DAY_NIGHT)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.SETUP_RETRY
    issue_id = f"tariff_unsupported_{entry.entry_id}"
    issue = ir.async_get(hass).async_get_issue(DOMAIN, issue_id)
    assert issue is not None
    assert issue.translation_placeholders["electricity"] == broken

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "contract"}
    )
    assert result["step_id"] == "ch_tariff"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"electricity_tariff": "Casa & PMI 24h-electricity"}
    )
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], _suggestions(result)
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None


async def test_removing_the_entry_removes_the_tariff_notice(
    hass: HomeAssistant, mock_ch: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(WEDNESDAY_10AM)
    entry = MockConfigEntry(domain=DOMAIN, data={**AIL_DAY_NIGHT, "grid_tariff": "Rete vecchia"})
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    issue_id = f"tariff_renamed_{entry.entry_id}"
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is not None
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None


async def test_removing_the_entry_removes_its_repair(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(datetime(2028, 1, 5, 10, 0, tzinfo=SWISS_TZ))
    aioclient_mock.get(AIL_URL, content=(FIXTURES / "ail-2027.json").read_bytes())
    aioclient_mock.post(
        LINDAS_ENDPOINT, text=(FIXTURES / "lindas-lugano-2027.json").read_text("utf-8")
    )
    entry = MockConfigEntry(domain=DOMAIN, data=AIL_DAY_NIGHT)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    issue_id = f"no_tariffs_in_force_{entry.entry_id}"
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is not None

    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None


async def test_fees_missing_from_the_file_come_from_elcom(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    """83 of 343 operators publish no fee in their file although ElCom lists some: the
    price adds ElCom's household fees then (here: no fee chosen, ElCom 2.22 Rp.)."""
    freezer.move_to(WEDNESDAY_10AM)
    answer = json.loads((FIXTURES / "lindas-lugano-2027.json").read_text("utf-8"))
    answer["results"]["bindings"][0]["charge"] = {"type": "literal", "value": "2.22"}
    aioclient_mock.post(LINDAS_ENDPOINT, text=json.dumps(answer))
    aioclient_mock.get(AIL_URL, content=(FIXTURES / "ail-2027.json").read_bytes())
    entry = MockConfigEntry(domain=DOMAIN, data={**AIL_DAY_NIGHT, "regional_tariff": []})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    entity_id = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_price")
    price = hass.states.get(entity_id)
    assert price.attributes["other_fees_from_elcom"] == pytest.approx(2.22)
    high = (0.0975 + 0.068 + 0.0222 + 0.0285) * (1 + SWISS_VAT)  # as with AIL's own fees
    assert float(price.state) == pytest.approx(high, abs=1e-5)


async def test_metering_from_elcom_in_the_fixed_charges(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    """AIL lists metering apart from the grid fee; ElCom's 1.413 Rp. is 5.30 CHF a month."""
    freezer.move_to(WEDNESDAY_10AM)
    answer = json.loads((FIXTURES / "lindas-lugano-2027.json").read_text("utf-8"))
    answer["results"]["bindings"][0]["gridfix"] = {"type": "literal", "value": "0"}
    answer["results"]["bindings"][0]["metering"] = {"type": "literal", "value": "1.413"}
    aioclient_mock.post(LINDAS_ENDPOINT, text=json.dumps(answer))
    aioclient_mock.get(AIL_URL, content=(FIXTURES / "ail-2027.json").read_bytes())
    entry = MockConfigEntry(domain=DOMAIN, data=AIL_DAY_NIGHT)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    entity_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_monthly_fixed"
    )
    fixed = hass.states.get(entity_id)
    metering = 1.413 * 45 / 12
    assert float(fixed.state) == pytest.approx((8.55 + metering) * (1 + SWISS_VAT), abs=0.01)
    assert fixed.attributes["metering_from_elcom"] == pytest.approx(
        metering * (1 + SWISS_VAT), abs=0.01
    )


def _price(hass: HomeAssistant, entry: MockConfigEntry):
    entity_id = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_price")
    return hass.states.get(entity_id)


async def test_operator_site_down_keeps_the_last_copy(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    """Lausanne, 30 October 2026: the operator's site resets connections for hours. The
    file read in the morning still has today's prices: the sensors keep them."""
    freezer.move_to(WEDNESDAY_10AM)
    aioclient_mock.post(
        LINDAS_ENDPOINT, text=(FIXTURES / "lindas-lugano-2027.json").read_text("utf-8")
    )
    aioclient_mock.get(AIL_URL, content=(FIXTURES / "ail-2027.json").read_bytes())
    entry = MockConfigEntry(domain=DOMAIN, data=AIL_DAY_NIGHT)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    before = _price(hass, entry).state

    aioclient_mock.clear_requests()
    aioclient_mock.post(LINDAS_ENDPOINT, status=500)  # 503 is retried after 2 s
    aioclient_mock.get(AIL_URL, status=500)
    freezer.tick(timedelta(hours=12, minutes=1))  # the file is read again twice a day
    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    price = _price(hass, entry)
    assert before != "unavailable"
    low = (0.086 + 0.061 + 0.0102 + 0.012 + 0.0285) * (1 + SWISS_VAT)  # 22:01: night price
    assert float(price.state) == pytest.approx(low, abs=1e-5)
    assert price.attributes["tariff_file_offline_copy"] is True
    assert (
        ir.async_get(hass).async_get_issue(DOMAIN, f"no_tariffs_in_force_{entry.entry_id}") is None
    )


async def test_restart_while_the_site_is_down(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict,
) -> None:
    """After a restart the copy on disk is used if it has today's prices."""
    freezer.move_to(WEDNESDAY_10AM)
    entry = MockConfigEntry(domain=DOMAIN, data=AIL_DAY_NIGHT)
    document = json.loads((FIXTURES / "ail-2027.json").read_text("utf-8"))
    hass_storage[f"corrente.tariff_file.{entry.entry_id}"] = {
        "version": 1, "key": f"corrente.tariff_file.{entry.entry_id}",
        "data": {"url": AIL_URL, "document": document},
    }  # fmt: skip
    aioclient_mock.post(LINDAS_ENDPOINT, status=500)  # 503 is retried after 2 s
    aioclient_mock.get(AIL_URL, status=500)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    price = _price(hass, entry)
    high = (0.0975 + 0.068 + 0.0102 + 0.012 + 0.0285) * (1 + SWISS_VAT)
    assert float(price.state) == pytest.approx(high, abs=1e-5)
    assert price.attributes["tariff_file_offline_copy"] is True


async def test_copy_saved_and_removed_with_the_entry(
    hass: HomeAssistant, mock_ch: AiohttpClientMocker, freezer: FrozenDateTimeFactory,
    hass_storage: dict,
) -> None:  # fmt: skip
    freezer.move_to(WEDNESDAY_10AM)
    entry = MockConfigEntry(domain=DOMAIN, data=AIL_DAY_NIGHT)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    key = f"corrente.tariff_file.{entry.entry_id}"
    assert hass_storage[key]["data"]["url"] == AIL_URL
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert key not in hass_storage


async def test_restart_while_elcom_is_down_keeps_the_last_check(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict,
) -> None:
    """Without ElCom all federal charges would be added; the last check for the same
    file and tariffs is used instead (here: charges already in the grid tariff)."""
    freezer.move_to(WEDNESDAY_10AM)
    entry = MockConfigEntry(domain=DOMAIN, data=AIL_DAY_NIGHT)
    key = json.dumps(
        [AIL_URL, 2027, AIL_DAY_NIGHT["grid_tariff"], [AIL_DAY_NIGHT["regional_tariff"]]]
    )
    hass_storage[f"corrente.elcom_check.{entry.entry_id}"] = {
        "version": 1, "key": f"corrente.elcom_check.{entry.entry_id}",
        "data": {key: {"federal_per_kwh": 0.0, "other_fees_per_kwh": 0.0,
                       "grid_monthly_base": None, "metering_monthly": 0.0}},
    }  # fmt: skip
    aioclient_mock.post(LINDAS_ENDPOINT, status=500)
    aioclient_mock.get(AIL_URL, content=(FIXTURES / "ail-2027.json").read_bytes())
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    price = _price(hass, entry)
    without_charges = (0.0975 + 0.068 + 0.0102 + 0.012) * (1 + SWISS_VAT)
    assert float(price.state) == pytest.approx(without_charges, abs=1e-5)
