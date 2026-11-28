"""Nice-O-Meter web interface: a self-hosted page and JSON API served by the gauge itself.

The page (index.html, gzipped into flash at build time) is open to view. Every change goes
through POST /api/set and needs the web PIN, which is checked on the device. The component
also keeps a small logbook of niceness changes in flash, applies the selected time zone, runs the optional daily
reset to OK, and
guards ESPHome's web firmware upload (/update) with the same PIN. While the Wi-Fi setup network
is up it serves its own setup page (setup.html) in place of ESPHome's stock captive portal page.
"""

import gzip
from pathlib import Path

import esphome.codegen as cg
from esphome.components import number, select, switch, text, time, web_server_base
from esphome.components.web_server_base import CONF_WEB_SERVER_BASE_ID
import esphome.config_validation as cv
from esphome.const import CONF_ID
from esphome.core import CORE, HexInt

CODEOWNERS = ["@mitchtech"]
DEPENDENCIES = ["network", "time"]
AUTO_LOAD = ["web_server_base"]

CONF_NICENESS = "niceness"
CONF_ZONE = "zone"
CONF_LED_BRIGHTNESS = "led_brightness"
CONF_NIGHT_START = "night_start"
CONF_NIGHT_END = "night_end"
CONF_PULSE_COAL = "pulse_coal"
CONF_PULSE_CENTER = "pulse_center"
CONF_PULSE_SUPER = "pulse_super"
CONF_ASSEMBLY_HOLD = "assembly_hold"
CONF_DAILY_RESET = "daily_reset"
CONF_RESET_HOUR = "reset_hour"
CONF_PIN_TEXT = "pin_text"
CONF_TIMEZONE_SELECT = "timezone_select"
CONF_TIME_ID = "time_id"
CONF_RAW_DATA_ID = "raw_data_id"
CONF_SETUP_DATA_ID = "setup_data_id"

nice_web_ns = cg.esphome_ns.namespace("nice_web")
NiceWeb = nice_web_ns.class_("NiceWeb", cg.Component)

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(NiceWeb),
        cv.GenerateID(CONF_RAW_DATA_ID): cv.declare_id(cg.uint8),
        cv.GenerateID(CONF_SETUP_DATA_ID): cv.declare_id(cg.uint8),
        cv.GenerateID(CONF_WEB_SERVER_BASE_ID): cv.use_id(web_server_base.WebServerBase),
        cv.Required(CONF_NICENESS): cv.use_id(number.Number),
        cv.Required(CONF_ZONE): cv.use_id(select.Select),
        cv.Required(CONF_LED_BRIGHTNESS): cv.use_id(number.Number),
        cv.Required(CONF_NIGHT_START): cv.use_id(number.Number),
        cv.Required(CONF_NIGHT_END): cv.use_id(number.Number),
        cv.Required(CONF_PULSE_COAL): cv.use_id(number.Number),
        cv.Required(CONF_PULSE_CENTER): cv.use_id(number.Number),
        cv.Required(CONF_PULSE_SUPER): cv.use_id(number.Number),
        cv.Required(CONF_ASSEMBLY_HOLD): cv.use_id(switch.Switch),
        cv.Required(CONF_DAILY_RESET): cv.use_id(switch.Switch),
        cv.Required(CONF_RESET_HOUR): cv.use_id(number.Number),
        cv.Required(CONF_PIN_TEXT): cv.use_id(text.Text),
        cv.Required(CONF_TIMEZONE_SELECT): cv.use_id(select.Select),
        cv.Required(CONF_TIME_ID): cv.use_id(time.RealTimeClock),
    }
).extend(cv.COMPONENT_SCHEMA)


def _timezone_options(select_id) -> list[str]:
    """The options of the time zone select, read from the full validated config."""
    for conf in CORE.config.get("select", []):
        if conf.get(CONF_ID) == select_id:
            return list(conf["options"])
    raise cv.Invalid(f"time zone select {select_id} not found")


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)

    for key, setter in (
        (CONF_NICENESS, "set_niceness"),
        (CONF_ZONE, "set_zone"),
        (CONF_LED_BRIGHTNESS, "set_led_brightness"),
        (CONF_NIGHT_START, "set_night_start"),
        (CONF_NIGHT_END, "set_night_end"),
        (CONF_PULSE_COAL, "set_pulse_coal"),
        (CONF_PULSE_CENTER, "set_pulse_center"),
        (CONF_PULSE_SUPER, "set_pulse_super"),
        (CONF_ASSEMBLY_HOLD, "set_assembly_hold"),
        (CONF_DAILY_RESET, "set_daily_reset"),
        (CONF_RESET_HOUR, "set_reset_hour"),
        (CONF_PIN_TEXT, "set_pin_text"),
        (CONF_TIMEZONE_SELECT, "set_timezone_select"),
        (CONF_TIME_ID, "set_time"),
    ):
        cg.add(getattr(var, setter)(await cg.get_variable(config[key])))

    # Registered here, ahead of every component's setup(), so the handler comes before the
    # captive portal (which would otherwise answer every request on the setup network with
    # ESPHome's stock page) and before ESPHome's web OTA handler (so uploads need the PIN).
    base = await cg.get_variable(config[CONF_WEB_SERVER_BASE_ID])
    cg.add(base.add_handler(var))

    # The pages, gzipped into flash: the gauge page, and the Wi-Fi setup page served while the
    # setup network is up.
    for name, data_id, setter in (
        ("index.html", CONF_RAW_DATA_ID, "set_page"),
        ("setup.html", CONF_SETUP_DATA_ID, "set_setup_page"),
    ):
        page = (Path(__file__).parent / name).read_bytes()
        data = gzip.compress(page, compresslevel=9, mtime=0)
        arr = cg.progmem_array(config[data_id], [HexInt(b) for b in data])
        cg.add(getattr(var, setter)(arr, len(data)))

    # Each time zone option is converted to ESPHome's parsed form here, because the firmware
    # has no POSIX TZ parser at runtime. The option names are IANA keys such as
    # America/New_York, or UTC.
    from aioesphomeapi.posix_tz import parse_posix_tz

    from esphome.components.time import _dst_rule_type_map, validate_tz

    type_map = _dst_rule_type_map()
    for index, name in enumerate(_timezone_options(config[CONF_TIMEZONE_SELECT])):
        parsed = parse_posix_tz(validate_tz(name))
        cg.add(cg.RawStatement("{"))
        cg.add(cg.RawExpression("time::ParsedTimezone tz{}"))
        cg.add(cg.RawExpression(f"tz.std_offset_seconds = {parsed.std_offset_seconds}"))
        cg.add(cg.RawExpression(f"tz.dst_offset_seconds = {parsed.dst_offset_seconds}"))
        for prefix, rule in (("tz.dst_start", parsed.dst_start), ("tz.dst_end", parsed.dst_end)):
            cg.add(cg.RawExpression(f"{prefix}.time_seconds = {rule.time_seconds}"))
            cg.add(cg.RawExpression(f"{prefix}.day = {rule.day}"))
            cg.add(cg.RawExpression(f"{prefix}.type = {type_map[rule.type]}"))
            cg.add(cg.RawExpression(f"{prefix}.month = {rule.month}"))
            cg.add(cg.RawExpression(f"{prefix}.week = {rule.week}"))
            cg.add(cg.RawExpression(f"{prefix}.day_of_week = {rule.day_of_week}"))
        cg.add(var.add_timezone(cg.RawExpression("tz")))
        cg.add(cg.RawStatement("}"))
