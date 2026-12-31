"""Keeps a Swiss operator's tariff file, and its dynamic prices, up to date."""

from __future__ import annotations

import json
import logging
import zlib
from dataclasses import asdict, dataclass, replace
from datetime import UTC, date, datetime, time, timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CANTON,
    CONF_ELECTRICITY_TARIFF,
    CONF_GRID_TARIFF,
    CONF_MUNICIPALITY,
    CONF_MUNICIPALITY_NAME,
    CONF_OPERATOR_ID,
    CONF_OPERATOR_NAME,
    CONF_REGIONAL_TARIFF,
    CONF_TARIFF_URL,
    DOMAIN,
    ISSUES_URL,
)
from .core.dynamic import DynamicTariffError, async_fetch_prices
from .core.elcom import (
    ElcomError,
    TariffFileError,
    async_fetch_tariff_document,
    async_operators_for,
    async_tariff_url_candidates,
)
from .core.schedule import Segment
from .core.switzerland import (
    SWISS_TZ,
    SwissContract,
    Tariff,
    UnsupportedTariffError,
    api_price_type,
    by_time_of_day,
    canton_of,
    federal_addition,
    fee_applies,
    follow_name,
    metering_per_month,
    missing_fees,
    parse_tariffs,
    regional_names,
    same_use,
    successor,
    suggest_grid,
    suggest_matching,
    tariffs_on,
    yearly_fee_as_monthly,
)

_LOGGER = logging.getLogger(__name__)

# The tariff file is read twice a day. Dynamic prices for tomorrow come out
# between late morning and early evening (CKW about 11:20, Groupe E 14:50, EKZ
# 17:50), so from noon plus a minute of its own each installation checks every
# half hour until they are there; usually that is a few calls a day.
FILE_MAX_AGE = timedelta(hours=12)
UPDATE_INTERVAL = timedelta(minutes=30)
_TOMORROW_FROM = time(12, 0)
# How long before the user's tariffs end the next ones are looked up: as far as the
# "next price change" sensor looks ahead.
NEXT_TARIFFS_AHEAD = timedelta(days=8)


@dataclass(frozen=True, slots=True)
class SwissTariffData:
    """The operator's tariffs and the contract chosen from them for today."""

    tariffs: list[Tariff]
    contract: SwissContract
    source_url: str
    # True when the federal charges were checked against ElCom for this operator.
    federal_checked: bool = False
    # True while the operator's file cannot be downloaded and the last copy is used.
    offline_copy: bool = False


@dataclass(slots=True)
class NextTariffs:
    """The tariffs that follow the current ones, read before they start."""

    day: date  # the first day they are in force
    checked: datetime
    url: str | None = None  # None: not found yet
    document: dict | None = None
    tariffs: list[Tariff] | None = None


def tariff_file_store(hass: HomeAssistant, entry_id: str) -> Store[dict]:
    """The last tariff file read for an entry, kept for when the operator's site is down."""
    return Store(hass, 1, f"{DOMAIN}.tariff_file.{entry_id}")


def elcom_check_store(hass: HomeAssistant, entry_id: str) -> Store[dict]:
    """The last ElCom checks of an entry, kept for when ElCom does not answer."""
    return Store(hass, 1, f"{DOMAIN}.elcom_check.{entry_id}")


@dataclass(frozen=True, slots=True)
class ElcomCheck:
    """What ElCom's household figures add to the file: federal charges and missing fees."""

    federal_per_kwh: float | None = None  # None: not checked, all charges are added
    other_fees_per_kwh: float = 0.0
    grid_monthly_base: float | None = None  # when the file gives the yearly fee as monthly
    metering_monthly: float = 0.0  # CHF without VAT, when the file leaves it out
    # ElCom's household grid figure, surcharge, year and grid price per kWh, to find the
    # grid tariff again when the operator renamed it.
    grid_figures: tuple[float, float, int, float | None] | None = None


def select_contract(
    tariffs: list[Tariff],
    options: dict,
    day: date,
    check: ElcomCheck | None = None,
    by_time: bool | None = None,
) -> SwissContract:
    """Pick the user's tariffs that are in force on ``day``.

    Operators often rename tariffs from one year to the next. When only the year
    changed ("… 2026" → "… 2027") the tariff is followed. Otherwise it is a guess, and
    ``renamed_tariffs`` says so: the closest name for the energy, the grid tariff that
    goes with it (by name alone "Standart Netznutzung" became "MS Netz Industrie").
    ``by_time`` is whether the chosen energy price changed during the day.
    """

    municipality = options.get(CONF_MUNICIPALITY)
    municipality_name = options.get(CONF_MUNICIPALITY_NAME)
    fees: list[Tariff] = []
    for name in regional_names(options.get(CONF_REGIONAL_TARIFF)):
        # BKW gives the fees of each municipality the same name: take the user's.
        # EKZ: three fees called "Gemeinde- und Kantonalabgaben", for ZH, for Menzingen
        # and for large consumers; the one for the user's place, whatever the file order.
        here = [
            t
            for t in tariffs_on(tariffs, "regional_fees", day)
            if fee_applies(t, municipality, municipality_name, canton_of(municipality))
        ]
        fees_now = tariffs_on(tariffs, "regional_fees", day)
        fee = (
            follow_name(name, here, day.year)
            or follow_name(name, fees_now, day.year)
            or suggest_matching(name, here or fees_now)
        )
        if fee is not None and fee not in fees:  # two old names can lead to one fee
            fees.append(fee)
    name, energies = options[CONF_ELECTRICITY_TARIFF], tariffs_on(tariffs, "electricity", day)
    electricity = follow_name(name, energies, day.year) or successor(name, energies, by_time)
    name, grids = options[CONF_GRID_TARIFF], tariffs_on(tariffs, "grid", day)
    grid = follow_name(name, grids, day.year)
    if grid is None and electricity is not None:
        grid = suggest_grid(
            electricity,
            same_use(name, grids),
            municipality,
            municipality_name,
            check.grid_figures if check else None,
        )
    if electricity is None or grid is None:
        raise UnsupportedTariffError(f"no tariff of the operator is in force on {day}")
    if check is not None and check.grid_monthly_base is not None:
        grid = replace(grid, monthly_base=check.grid_monthly_base)
    return SwissContract(
        electricity=electricity,
        grid=grid,
        regional_fees=fees,
        canton=options.get(CONF_CANTON) or canton_of(municipality),
        municipality=municipality,
        municipality_name=municipality_name,
        federal_per_kwh=check.federal_per_kwh if check else None,
        other_fees_per_kwh=check.other_fees_per_kwh if check else 0.0,
        metering_monthly=check.metering_monthly if check else 0.0,
    )


def renamed_tariffs(
    tariffs: list[Tariff], contract: SwissContract, options: dict, day: date
) -> list[tuple[str, str]]:
    """Chosen tariffs that are gone, each with the one used instead."""
    chosen = (
        ("electricity", options[CONF_ELECTRICITY_TARIFF], contract.electricity.name),
        ("grid", options[CONF_GRID_TARIFF], contract.grid.name),
    )
    return [
        (old, new)
        for tariff_type, old, new in chosen
        if follow_name(old, tariffs_on(tariffs, tariff_type, day), day.year) is None
    ]


def renamed_issue_id(entry_id: str) -> str:
    """The Repairs issue raised while a tariff the user chose is gone."""
    return f"tariff_renamed_{entry_id}"


def unsupported_issue_id(entry_id: str) -> str:
    """The Repairs issue raised while the user's tariff cannot be calculated."""
    return f"tariff_unsupported_{entry_id}"


async def async_saved_tariffs(hass: HomeAssistant, entry_id: str) -> list[Tariff]:
    """The tariffs of the last file read, also while the entry is not running."""
    saved = await tariff_file_store(hass, entry_id).async_load()
    return parse_tariffs(saved["document"]) if saved else []


def no_tariffs_issue_id(entry_id: str) -> str:
    """The Repairs issue raised while the operator has no tariffs in force."""
    return f"no_tariffs_in_force_{entry_id}"


class SwissTariffCoordinator(DataUpdateCoordinator[SwissTariffData]):
    """Downloads the tariff file twice a day and follows it across years."""

    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self._url: str = entry.data[CONF_TARIFF_URL]
        self._checks: dict[tuple, ElcomCheck] = {}
        self._file: tuple[list[Tariff], datetime, date] | None = None
        # The last file read (url, document), saved to disk when it changes.
        self._read: tuple[str, dict] | None = None
        self._saved: int | None = None
        # The chosen energy tariff's name and whether its price changed during the day,
        # kept for the year in which the operator drops that name.
        self._shape: tuple[str, bool] | None = None
        self._shape_loaded = False
        self._store = tariff_file_store(hass, entry.entry_id)
        self._check_store = elcom_check_store(hass, entry.entry_id)
        self._offline = False
        self._next: NextTariffs | None = None
        self._change_refresh: tuple[date, CALLBACK_TYPE] | None = None
        entry.async_on_unload(self._cancel_change_refresh)
        self._dynamic: dict[tuple[str, str], list[Segment]] = {}
        self._dynamic_attempt: dict[tuple[str, str], datetime] = {}
        # A stable minute per installation, 0-59, so not everyone calls at once.
        self._minute = zlib.crc32(entry.entry_id.encode()) % 60

    async def _async_update_data(self) -> SwissTariffData:
        options = {**self.config_entry.data, **self.config_entry.options}
        now = dt_util.utcnow()
        today = now.astimezone(SWISS_TZ).date()
        session = async_get_clientsession(self.hass)
        if not self._shape_loaded:
            shape = (await self._store.async_load() or {}).get("shape")
            self._shape = (shape[0], shape[1]) if shape else None
            self._shape_loaded = True
        self._start_next(now, today)
        try:
            if self._file is None or now - self._file[1] >= FILE_MAX_AGE or self._file[2] != today:
                fetched = now
                tariffs = await self._async_load(session, self._url, today)
                try:
                    if tariffs is None:
                        # A new year, or the operator moved its file: ask ElCom again.
                        tariffs = await self._async_find_file(session, options, today)
                    self._offline = False
                    await self._async_save()
                except (UpdateFailed, ElcomError):
                    # The operator's site (or ElCom) does not answer: the last copy is
                    # still right if it has prices for today. Lausanne, 30 October 2026:
                    # "connection reset" for hours. Tried again at each refresh.
                    tariffs = await self._async_last_copy(today)
                    if tariffs is None:
                        raise
                    if not self._offline:
                        _LOGGER.warning(
                            "Tariff file not reachable, using the last copy: %s", self._url
                        )
                    self._offline = True
                    fetched = now - FILE_MAX_AGE
                self._file = (tariffs, fetched, today)
                issue_id = no_tariffs_issue_id(self.config_entry.entry_id)
                ir.async_delete_issue(self.hass, DOMAIN, issue_id)
            tariffs = self._file[0]
            await self._async_remember_shape(options, tariffs, today)
            check = await self._async_elcom_check(session, options, today, tariffs)
            contract = select_contract(tariffs, options, today, check, self._by_time(options))
        except ElcomError as err:
            raise UpdateFailed(str(err)) from err
        except UnsupportedTariffError as err:
            self._report_unsupported(options)
            raise UpdateFailed(str(err)) from err
        ir.async_delete_issue(self.hass, DOMAIN, unsupported_issue_id(self.config_entry.entry_id))
        self._report_renamed(renamed_tariffs(tariffs, contract, options, today), options)
        contract = await self._async_with_following(session, options, contract, tariffs, now)
        if contract.dynamic_tariffs:
            contract = contract.with_dynamic_prices(
                await self._async_dynamic(session, contract, now)
            )
        return SwissTariffData(
            tariffs=tariffs,
            contract=contract,
            source_url=self._url,
            federal_checked=check.federal_per_kwh is not None,
            offline_copy=self._offline,
        )

    def _start_next(self, now: datetime, today: date) -> None:
        """On the first day of the next tariffs, use the file read ahead: no wait for the
        operator's site and ElCom in the first minutes of the year."""
        ahead = self._next
        if ahead is None or ahead.day > today:
            return
        self._next = None
        if ahead.tariffs is None or ahead.url is None or ahead.document is None:
            return
        if ahead.url != self._url and tariffs_on(ahead.tariffs, "electricity", today):
            self._url = ahead.url
            self._read = (ahead.url, ahead.document)
            self._file = (ahead.tariffs, now, today)
            self._offline = False
            self.hass.async_create_task(self._async_save(), eager_start=False)

    @callback
    def _cancel_change_refresh(self) -> None:
        if self._change_refresh is not None:
            self._change_refresh[1]()
            self._change_refresh = None

    def _refresh_on(self, day: date) -> None:
        """Refresh in the first minute of ``day``, when other tariffs start: a dynamic
        tariff may move to another address (EKZ 2027 has one per zone), and Repairs should
        say at once what changed. The second differs per installation."""
        if self._change_refresh is not None:
            if self._change_refresh[0] == day:
                return
            self._cancel_change_refresh()

        async def refresh(_now: datetime) -> None:
            self._change_refresh = None
            await self.async_request_refresh()

        moment = datetime.combine(day, time(0, 0, max(self._minute, 1)), SWISS_TZ)
        self._change_refresh = (
            day,
            async_track_point_in_utc_time(self.hass, refresh, moment.astimezone(UTC)),
        )

    async def _async_with_following(
        self,
        session,
        options: dict,
        contract: SwissContract,
        tariffs: list[Tariff],
        now: datetime,
    ) -> SwissContract:
        """Add the tariffs that follow, once the current ones are about to end."""
        today = now.astimezone(SWISS_TZ).date()
        if contract.ends_on - today >= NEXT_TARIFFS_AHEAD:
            return contract
        day = contract.ends_on + timedelta(days=1)
        self._refresh_on(day)
        url: str | None = self._url
        following: list[Tariff] | None = tariffs
        if not (tariffs_on(tariffs, "electricity", day) and tariffs_on(tariffs, "grid", day)):
            ahead = self._next
            if ahead is None or ahead.day != day or now - ahead.checked >= FILE_MAX_AGE:
                known = ahead if ahead is not None and ahead.day == day else None
                ahead = NextTariffs(day, now)
                try:
                    found = await self._async_search(session, options, day)
                except ElcomError as err:
                    _LOGGER.debug("Tariffs from %s not looked up: %s", day, err)
                    found = None
                if found is not None:
                    ahead.url, ahead.document, ahead.tariffs = found
                elif known is not None:  # the last one read is better than none
                    ahead.url, ahead.document, ahead.tariffs = (
                        known.url,
                        known.document,
                        known.tariffs,
                    )
                self._next = ahead
            url, following = ahead.url, ahead.tariffs
        if url is None or following is None:
            return contract
        try:
            check = await self._async_elcom_check(session, options, day, following, url)
            chosen = select_contract(following, options, day, check, self._by_time(options))
            return contract.with_following(chosen, day)
        except UnsupportedTariffError as err:
            _LOGGER.debug("Tariffs from %s cannot be calculated: %s", day, err)
            return contract

    def _report_unsupported(self, options: dict) -> None:
        """Say in Repairs that the user's tariff cannot be calculated: a mistake in the new
        year's file (Merenschwand 2027: two prices at the same hours, without months)."""
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            unsupported_issue_id(self.config_entry.entry_id),
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="tariff_unsupported",
            translation_placeholders={
                "operator": options.get(CONF_OPERATOR_NAME) or str(options[CONF_OPERATOR_ID]),
                "electricity": options[CONF_ELECTRICITY_TARIFF],
                "grid": options[CONF_GRID_TARIFF],
                "issues_url": ISSUES_URL,
            },
        )

    def _report_renamed(self, renamed: list[tuple[str, str]], options: dict) -> None:
        """Say in Repairs which tariff replaced one that is gone, or that all is well."""
        issue_id = renamed_issue_id(self.config_entry.entry_id)
        if not renamed:
            ir.async_delete_issue(self.hass, DOMAIN, issue_id)
            return
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            issue_id,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="tariff_renamed",
            translation_placeholders={
                "operator": options.get(CONF_OPERATOR_NAME) or str(options[CONF_OPERATOR_ID]),
                "changes": "\n".join(f"- {old} → **{new}**" for old, new in renamed),
            },
        )

    async def _async_dynamic(
        self, session, contract: SwissContract, now: datetime
    ) -> dict[str, list[Segment]]:
        """Today's and, once published, tomorrow's prices of the dynamic tariffs."""
        local = now.astimezone(SWISS_TZ)
        midnight = datetime.combine(local.date(), time(0, 0), SWISS_TZ)
        day_after = datetime.combine(local.date() + timedelta(days=2), time(0, 0), SWISS_TZ)
        tomorrow_noon = datetime.combine(
            local.date() + timedelta(days=1), time(12, 0), SWISS_TZ
        ).astimezone(UTC)
        tomorrow_due = local >= datetime.combine(
            local.date(), _TOMORROW_FROM, SWISS_TZ
        ) + timedelta(minutes=self._minute)
        prices: dict[str, list[Segment]] = {}
        for tariff in contract.dynamic_tariffs:
            assert tariff.dynamic_url is not None  # checked by check_supported
            key = (tariff.dynamic_url, tariff.tariff_type)
            known = [s for s in self._dynamic.get(key, []) if s.end > midnight]
            need_today = not _covers(known, now)
            need_tomorrow = tomorrow_due and not _covers(known, tomorrow_noon)
            last = self._dynamic_attempt.get(key)
            if need_today or (need_tomorrow and (last is None or now - last >= UPDATE_INTERVAL)):
                self._dynamic_attempt[key] = now
                try:
                    fresh = await async_fetch_prices(
                        session, tariff.dynamic_url, api_price_type(tariff), midnight, day_after
                    )
                except DynamicTariffError as err:
                    if need_today:
                        raise UpdateFailed(f"{tariff.name}: dynamic prices: {err}") from err
                    _LOGGER.debug("Tomorrow's prices of %s not available yet: %s", tariff.name, err)
                else:
                    by_start = {s.start: s for s in known} | {s.start: s for s in fresh}
                    known = [by_start[start] for start in sorted(by_start)]
            if not _covers(known, now):
                raise UpdateFailed(f"{tariff.name}: no dynamic price published for now")
            self._dynamic[key] = known
            prices[tariff.tariff_type] = known
        return prices

    async def _async_elcom_check(
        self, session, options: dict, today: date, tariffs: list[Tariff], url: str | None = None
    ) -> ElcomCheck:
        """Federal charges and missing fees for this contract, checked with ElCom once per
        file, year and choice of tariffs."""
        key = (
            url or self._url,
            today.year,
            options[CONF_GRID_TARIFF],
            tuple(regional_names(options.get(CONF_REGIONAL_TARIFF))),
        )
        if key in self._checks:
            return self._checks[key]
        try:
            operators = await async_operators_for(session, options[CONF_MUNICIPALITY], today.year)
        except ElcomError:
            # Tried again at the next refresh. Meanwhile the last check for the same
            # file and tariffs, if any: without it all federal charges are added, 2.85 Rp.
            # too many where the grid tariff holds them (EKZ).
            saved = (await self._check_store.async_load() or {}).get(json.dumps(list(key)))
            return ElcomCheck(**saved) if saved else ElcomCheck()
        federal, other_fees, grid_base, metering = None, 0.0, None, 0.0
        figures = next(
            (
                (o.grid_h4_rp, o.aidfee_rp, today.year, o.grid_working_rp)
                for o in operators
                if o.operator_id == options[CONF_OPERATOR_ID]
                and o.grid_h4_rp is not None
                and o.aidfee_rp is not None
            ),
            None,
        )
        options_contract = select_contract(  # the user's tariffs
            tariffs, options, today, ElcomCheck(grid_figures=figures), self._by_time(options)
        )
        for operator in operators:
            if operator.operator_id != options[CONF_OPERATOR_ID]:
                continue
            if operator.grid_h4_rp is not None and operator.aidfee_rp is not None:
                federal = federal_addition(
                    tariffs_on(tariffs, "grid", today),
                    operator.grid_h4_rp,
                    operator.aidfee_rp,
                    today.year,
                    chosen=options_contract.grid,
                    elcom_working_rp=operator.grid_working_rp,
                )
            grid_base = yearly_fee_as_monthly(options_contract.grid, operator.grid_fix_chf)
            grid = options_contract.grid
            if grid_base is not None:
                grid = replace(grid, monthly_base=grid_base)
            place = (
                options_contract.canton,
                options_contract.municipality,
                options_contract.municipality_name,
            )
            metering = metering_per_month(
                sum(t.base_for(*place) for t in (grid, *options_contract.regional_fees)),
                operator.grid_fix_chf,
                operator.metering_rp,
            )
            if operator.charge_rp is not None:
                other_fees = missing_fees(
                    options_contract.regional_fees,
                    options_contract.canton,
                    options_contract.municipality,
                    options_contract.municipality_name,
                    operator.charge_rp,
                    today.year,
                )
            break
        self._checks[key] = ElcomCheck(federal, other_fees, grid_base, metering, figures)
        saved = await self._check_store.async_load() or {}
        saved[json.dumps(list(key))] = asdict(self._checks[key])
        await self._check_store.async_save(saved)
        return self._checks[key]

    async def _async_load(self, session, url: str, today: date) -> list[Tariff] | None:
        """Tariffs from ``url`` if the file is readable and has tariffs in force today."""
        if (read := await self._async_read(session, url, today)) is None:
            return None
        self._read = (url, read[0])
        return read[1]

    async def _async_read(self, session, url: str, day: date) -> tuple[dict, list[Tariff]] | None:
        """The file at ``url`` and its tariffs, if it has some in force on ``day``."""
        try:
            document = await async_fetch_tariff_document(session, url)
        except TariffFileError:
            return None
        tariffs = parse_tariffs(document)
        return (document, tariffs) if tariffs_on(tariffs, "electricity", day) else None

    async def _async_save(self) -> None:
        """Keep the file just read on disk, when it changed."""
        if self._read is None:
            return
        digest = hash((json.dumps(self._read[1], sort_keys=True), self._shape))
        if digest != self._saved:
            await self._store.async_save(
                {"url": self._read[0], "document": self._read[1], "shape": self._shape}
            )
            self._saved = digest

    async def _async_remember_shape(
        self, options: dict, tariffs: list[Tariff], today: date
    ) -> None:
        """While the chosen energy tariff is in the file, note its shape."""
        name = options[CONF_ELECTRICITY_TARIFF]
        tariff = follow_name(name, tariffs_on(tariffs, "electricity", today), today.year)
        if tariff is None or self._shape == (shape := (name, by_time_of_day(tariff))):
            return
        self._shape = shape
        await self._async_save()

    def _by_time(self, options: dict) -> bool | None:
        """Whether the chosen energy price changed during the day, if known."""
        if self._shape is None or self._shape[0] != options[CONF_ELECTRICITY_TARIFF]:
            return None
        return self._shape[1]

    async def _async_last_copy(self, today: date) -> list[Tariff] | None:
        """The last file read (in memory, else on disk) if it has tariffs in force today."""
        if self._file is not None and tariffs_on(self._file[0], "electricity", today):
            return self._file[0]
        saved = await self._store.async_load()
        if not saved:
            return None
        tariffs = parse_tariffs(saved["document"])
        if not tariffs_on(tariffs, "electricity", today):
            return None  # a new year: Repairs explains it
        self._url = saved["url"]
        return tariffs

    async def _async_search(
        self, session, options: dict, day: date
    ) -> tuple[str, dict, list[Tariff]] | None:
        """Another file of the operator with tariffs in force on ``day``, from ElCom's links."""
        municipality, operator_id = options[CONF_MUNICIPALITY], options[CONF_OPERATOR_ID]
        current = [
            operator.tariff_url
            for operator in await async_operators_for(session, municipality, day.year)
            if operator.operator_id == operator_id
        ]
        candidates = await async_tariff_url_candidates(
            session, municipality, operator_id, day.year, current[0] if current else None
        )
        for url in candidates:
            if url != self._url and (read := await self._async_read(session, url, day)):
                _LOGGER.info("Tariff file for %s: %s", day.year, url)
                return url, *read
        return None

    async def _async_find_file(self, session, options: dict, today: date) -> list[Tariff]:
        if (found := await self._async_search(session, options, today)) is not None:
            url, document, tariffs = found
            self._url = url
            self._read = (url, document)
            return tariffs
        # Usually the operator has not published next year's file yet (or ElCom still
        # links last year's): say so in Repairs. The next refreshes try again.
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            no_tariffs_issue_id(self.config_entry.entry_id),
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="no_tariffs_in_force",
            translation_placeholders={
                "operator": options.get(CONF_OPERATOR_NAME) or str(options[CONF_OPERATOR_ID]),
                "date": today.isoformat(),
            },
        )
        raise UpdateFailed(f"no tariff file in force on {today} found for this operator")


def _covers(segments: list[Segment], moment: datetime) -> bool:
    return any(s.start <= moment < s.end for s in segments)
