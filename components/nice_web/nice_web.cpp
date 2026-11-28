#include "nice_web.h"

#include <cmath>
#include <cstdlib>

#include "esphome/core/application.h"
#include "esphome/core/hal.h"
#include "esphome/core/log.h"
#include "esphome/core/version.h"
#ifdef USE_CAPTIVE_PORTAL
#include "esphome/components/captive_portal/captive_portal.h"
#endif
#ifdef USE_API
#include "esphome/components/api/api_server.h"
#endif

namespace esphome::nice_web {

static const char *const TAG = "nice_web";

static constexpr uint32_t STATE_INTERVAL_MS = 500;
static constexpr uint32_t SAVE_INTERVAL_MS = 5 * 60 * 1000;
static constexpr uint8_t MAX_FAILURES = 5;
static constexpr uint32_t LOCKOUT_MS = 60 * 1000;

static bool valid_pin(const std::string &pin) {
  if (pin.size() < 4 || pin.size() > 8)
    return false;
  for (char c : pin)
    if (c < '0' || c > '9')
      return false;
  return true;
}

static bool parse_float(const std::string &s, float &out) {
  if (s.empty())
    return false;
  char *end = nullptr;
  out = strtof(s.c_str(), &end);
  return end != nullptr && *end == '\0' && std::isfinite(out);
}

static void json_number(std::string &out, const char *key, float v) {
  char buf[48];
  if (std::isnan(v)) {
    snprintf(buf, sizeof(buf), "\"%s\":null,", key);
  } else {
    snprintf(buf, sizeof(buf), "\"%s\":%g,", key, v);
  }
  out += buf;
}

void NiceWeb::setup() {
  this->pref_ = global_preferences->make_preference<LogStore>(fnv1_hash("nice_web_log"));
  if (!this->pref_.load(&this->log_) || this->log_.magic != LOG_MAGIC || this->log_.count > LOG_SIZE ||
      this->log_.head >= LOG_SIZE) {
    this->log_ = LogStore{};
    this->log_.magic = LOG_MAGIC;
  }
  // Entries from a previous boot that never got a clock cannot be placed in time any more.
  for (auto &e : this->log_.e)
    if (e.t & PENDING)
      e.t = 0;

  {
    std::string tz = "[";
    for (size_t i = 0; i < this->tz_select_->size(); i++) {
      if (i)
        tz += ',';
      tz += '"';
      tz += this->tz_select_->option_at(i);
      tz += '"';
    }
    tz += ']';
    std::lock_guard<std::mutex> guard(this->lock_);
    this->timezones_json_ = tz;
  }

  float n = this->niceness_->state;
  const int8_t boot_v = std::isnan(n) ? 0 : (int8_t) lroundf(n);
  // A run of restarts with nothing in between (for example the reboot every 15 minutes while
  // waiting for Wi-Fi setup) is logged once.
  bool repeat = false;
  if (this->log_.count > 0) {
    const auto &last = this->log_.e[(this->log_.head + LOG_SIZE - 1) % LOG_SIZE];
    repeat = last.src == SRC_BOOT && last.v == boot_v;
  }
  if (!repeat)
    this->add_entry_(boot_v, SRC_BOOT);
  this->niceness_->add_on_state_callback([this](float v) { this->on_niceness_(v); });
  this->apply_timezone_();
  this->build_state_();

  web_server_base::global_web_server_base->init();
}

void NiceWeb::dump_config() {
  ESP_LOGCONFIG(TAG,
                "Nice-O-Meter web interface:\n"
                "  Page: %u bytes gzipped\n"
                "  Logbook: %u of %u entries\n"
                "  Time zones: %u",
                (unsigned) this->page_len_, (unsigned) this->log_.count, (unsigned) LOG_SIZE,
                (unsigned) this->timezones_.size());
}

void NiceWeb::loop() {
  const uint32_t now_ms = millis();

  if (!this->clock_synced_ && this->time_->now().is_valid()) {
    // Convert entries recorded before the clock was set from uptime to epoch seconds.
    const uint32_t now_epoch = (uint32_t) this->time_->timestamp_now();
    const uint32_t up = now_ms / 1000;
    std::lock_guard<std::mutex> guard(this->lock_);
    for (auto &e : this->log_.e) {
      if (e.t & PENDING) {
        uint32_t at = e.t & ~PENDING;
        e.t = now_epoch - (up - std::min(at, up));
      }
    }
    this->clock_synced_ = true;
    this->log_dirty_ = true;
  }

  this->apply_timezone_();

  if (now_ms - this->last_state_ms_ >= STATE_INTERVAL_MS) {
    this->last_state_ms_ = now_ms;
    this->check_daily_reset_();
    this->build_state_();
  }

  if (this->log_dirty_ && now_ms - this->last_save_ms_ >= SAVE_INTERVAL_MS) {
    this->last_save_ms_ = now_ms;
    std::lock_guard<std::mutex> guard(this->lock_);
    this->pref_.save(&this->log_);
    this->log_dirty_ = false;
  }
}

void NiceWeb::on_shutdown() {
  if (!this->log_dirty_)
    return;
  std::lock_guard<std::mutex> guard(this->lock_);
  this->pref_.save(&this->log_);
  global_preferences->sync();
  this->log_dirty_ = false;
}

void NiceWeb::apply_timezone_() {
  auto index = this->tz_select_->active_index();
  if (!index.has_value() || (int) *index == this->applied_tz_ || *index >= this->timezones_.size())
    return;
  time::set_global_tz(this->timezones_[*index]);
  this->applied_tz_ = (int) *index;
  ESP_LOGI(TAG, "Time zone set to %s", this->tz_select_->option_at(*index));
}

// With the daily reset on, niceness returns to 0 (OK) once when the local clock reaches the reset
// hour. A gauge that is off or has no clock at that moment skips that day's reset.
void NiceWeb::check_daily_reset_() {
  if (!this->daily_reset_->state || std::isnan(this->reset_hour_->state))
    return;
  const ESPTime t = this->time_->now();
  if (!t.is_valid() || t.hour != (int) this->reset_hour_->state || t.minute != 0)
    return;
  const int key = t.day_of_year * 24 + t.hour;
  if (key == this->last_reset_key_)
    return;
  this->last_reset_key_ = key;
  const float n = this->niceness_->state;
  if (std::isnan(n) || lroundf(n) == 0)
    return;
  ESP_LOGI(TAG, "Daily reset: niceness %d to 0", (int) lroundf(n));
  this->next_source_ = SRC_RESET;
  this->set_number_(this->niceness_, 0);
  this->next_source_ = SRC_OTHER;
}

void NiceWeb::build_state_() {
  std::string s = "{";
  s.reserve(512);
  json_number(s, "n", this->niceness_->state);
  s += "\"zone\":\"";
  s += this->zone_->has_state() ? this->zone_->current_option().c_str() : "";
  s += "\",";
  json_number(s, "led", this->led_->state);
  json_number(s, "led_max", this->led_->traits.get_max_value());
  json_number(s, "night_start", this->night_start_->state);
  json_number(s, "night_end", this->night_end_->state);
  json_number(s, "pulse_coal", this->pulse_coal_->state);
  json_number(s, "pulse_center", this->pulse_center_->state);
  json_number(s, "pulse_super", this->pulse_super_->state);
  json_number(s, "reset_hour", this->reset_hour_->state);
  s += "\"daily_reset\":";
  s += this->daily_reset_->state ? "true" : "false";
  s += ',';
  s += "\"hold\":";
  s += this->hold_->state ? "true" : "false";
  s += ",\"tz\":\"";
  s += this->tz_select_->has_state() ? this->tz_select_->current_option().c_str() : "";
  s += "\",\"clock\":";
  const bool clock = this->time_->now().is_valid();
  s += clock ? "true" : "false";
  s += ',';
  {
    char buf[96];
    snprintf(buf, sizeof(buf), "\"epoch\":%lu,\"uptime\":%lu,",
             clock ? (unsigned long) this->time_->timestamp_now() : 0UL, (unsigned long) (millis() / 1000));
    s += buf;
  }
  s += "\"ha\":";
#ifdef USE_API
  s += (api::global_api_server != nullptr && api::global_api_server->is_connected()) ? "true" : "false";
#else
  s += "false";
#endif
  s += ",\"pin_set\":";
  const std::string pin = this->pin_text_->state;
  s += valid_pin(pin) ? "true" : "false";
  s += ",\"name\":\"";
  s += App.get_friendly_name();
  s += "\",\"version\":\"";
  s += ESPHOME_VERSION;
  s += "\",\"release\":\"";
#ifdef ESPHOME_PROJECT_VERSION
  s += ESPHOME_PROJECT_VERSION;
#endif
  s += "\"}";

  std::lock_guard<std::mutex> guard(this->lock_);
  this->state_json_ = std::move(s);
  this->pin_ = valid_pin(pin) ? pin : std::string();
}

void NiceWeb::on_niceness_(float v) {
  if (std::isnan(v))
    return;
  const int8_t iv = (int8_t) lroundf(v);
  const uint8_t src = this->next_source_;
  this->next_source_ = SRC_OTHER;
  if (this->log_.count > 0) {
    const auto &last = this->log_.e[(this->log_.head + LOG_SIZE - 1) % LOG_SIZE];
    if (last.v == iv)
      return;  // republished without a change
  }
  this->add_entry_(iv, src);
}

void NiceWeb::add_entry_(int8_t v, uint8_t src) {
  LogEntry e{};
  e.v = v;
  e.src = src;
  if (this->time_->now().is_valid()) {
    e.t = (uint32_t) this->time_->timestamp_now();
  } else {
    e.t = PENDING | (millis() / 1000);
  }
  std::lock_guard<std::mutex> guard(this->lock_);
  this->log_.e[this->log_.head] = e;
  this->log_.head = (this->log_.head + 1) % LOG_SIZE;
  if (this->log_.count < LOG_SIZE)
    this->log_.count++;
  this->log_dirty_ = true;
}

// ---- HTTP (runs on the web server task) ----

bool NiceWeb::locked_out_() const {
  const uint32_t until = this->lockout_until_.load();
  return until != 0 && (int32_t) (until - millis()) > 0;
}

void NiceWeb::note_failure_() {
  if (++this->failures_ >= MAX_FAILURES) {
    this->failures_ = 0;
    this->lockout_until_ = millis() + LOCKOUT_MS;
    ESP_LOGW(TAG, "Too many wrong PINs; changes locked for %u s", (unsigned) (LOCKOUT_MS / 1000));
  }
}

bool NiceWeb::pin_matches_(AsyncWebServerRequest *request) const {
  std::string pin;
  {
    std::lock_guard<std::mutex> guard(this->lock_);
    pin = this->pin_;
  }
  if (pin.empty())
    return true;  // no PIN set yet: the gauge is open until one is chosen
  return request->arg("pin") == pin;
}

static bool setup_network_up() {
#ifdef USE_CAPTIVE_PORTAL
  return captive_portal::global_captive_portal != nullptr && captive_portal::global_captive_portal->is_active();
#else
  return false;
#endif
}

bool NiceWeb::canHandle(AsyncWebServerRequest *request) const {
  char buf[AsyncWebServerRequest::URL_BUF_SIZE];
  const StringRef url = request->url_to(buf);
  if (request->method() == HTTP_POST && url == "/update") {
    // Claim (and refuse) a firmware upload unless a PIN is set and matches; otherwise leave it
    // to ESPHome's web OTA handler. This holds on the open setup network too.
    std::string pin;
    {
      std::lock_guard<std::mutex> guard(this->lock_);
      pin = this->pin_;
    }
    return pin.empty() || this->locked_out_() || request->arg("pin") != pin;
  }
  if (setup_network_up()) {
    // Every page shows Wi-Fi setup; the captive portal keeps its scan list and save endpoints.
    return request->method() == HTTP_GET && url != "/config.json" && url != "/wifisave";
  }
  if (request->method() == HTTP_GET)
    return url == "/" || url == "/view" || url == "/api/state" || url == "/api/log";
  return request->method() == HTTP_POST && url == "/api/set";
}

void NiceWeb::handleRequest(AsyncWebServerRequest *request) {
  char buf[AsyncWebServerRequest::URL_BUF_SIZE];
  const StringRef url = request->url_to(buf);

  if (request->method() == HTTP_GET && setup_network_up()) {
    auto *rsp = request->beginResponse(200, "text/html", this->setup_page_, this->setup_page_len_);
    rsp->addHeader("Content-Encoding", "gzip");
    rsp->addHeader("Cache-Control", "no-store");
    request->send(rsp);
    return;
  }
  if (url == "/" || url == "/view") {
    auto *rsp = request->beginResponse(200, "text/html", this->page_, this->page_len_);
    rsp->addHeader("Content-Encoding", "gzip");
    rsp->addHeader("Cache-Control", "no-cache");
    request->send(rsp);
    return;
  }
  if (url == "/api/state") {
    std::string body;
    {
      std::lock_guard<std::mutex> guard(this->lock_);
      body = this->state_json_;
      if (request->hasArg("full")) {
        body.pop_back();
        body += ",\"timezones\":";
        body += this->timezones_json_;
        body += '}';
      }
    }
    auto *rsp = request->beginResponse(200, "application/json", body);
    rsp->addHeader("Cache-Control", "no-store");
    request->send(rsp);
    return;
  }
  if (url == "/api/log") {
    this->send_log_(request);
    return;
  }
  if (url == "/api/set") {
    this->handle_set_(request);
    return;
  }
  if (url == "/update") {
    std::string pin;
    {
      std::lock_guard<std::mutex> guard(this->lock_);
      pin = this->pin_;
    }
    if (pin.empty()) {
      request->send(401, "text/plain", "Set a web PIN before updating firmware from the browser.");
    } else if (this->locked_out_()) {
      request->send(409, "text/plain", "Too many wrong PINs. Try again in a minute.");
    } else {
      this->note_failure_();
      request->send(401, "text/plain", "Wrong PIN.");
    }
    return;
  }
  request->send(404);
}

void NiceWeb::send_log_(AsyncWebServerRequest *request) {
  auto *stream = request->beginResponseStream("application/json");
  stream->addHeader("Cache-Control", "no-store");
  stream->print("[");
  {
    std::lock_guard<std::mutex> guard(this->lock_);
    const size_t start = (this->log_.head + LOG_SIZE - this->log_.count) % LOG_SIZE;
    for (size_t i = 0; i < this->log_.count; i++) {
      const auto &e = this->log_.e[(start + i) % LOG_SIZE];
      stream->printf("%s{\"t\":%lu,\"v\":%d,\"s\":%u}", i ? "," : "", (e.t & PENDING) ? 0UL : (unsigned long) e.t,
                     e.v, e.src);
    }
  }
  stream->print("]");
  request->send(stream);
}

void NiceWeb::handle_set_(AsyncWebServerRequest *request) {
  if (this->locked_out_()) {
    request->send(409, "application/json", "{\"error\":\"locked\"}");
    return;
  }
  if (!this->pin_matches_(request)) {
    this->note_failure_();
    request->send(401, "application/json", "{\"error\":\"pin\"}");
    return;
  }
  this->failures_ = 0;

  const std::string key = request->arg("key");
  const std::string value = request->arg("value");
  float v = 0;
  bool ok;
  // Option lists and number ranges are fixed after setup, so reading them here is safe.
  if (key == "zone") {
    ok = this->zone_->index_of(value).has_value();
  } else if (key == "tz") {
    ok = this->tz_select_->index_of(value).has_value();
  } else if (key == "hold" || key == "daily_reset") {
    ok = value == "1" || value == "0";
  } else if (key == "pin") {
    ok = value.empty() || valid_pin(value);
  } else if (key == "nudge") {
    ok = parse_float(value, v);  // the result is clamped to the niceness range
  } else if (number::Number *n = this->number_for_(key)) {
    ok = parse_float(value, v) && v >= n->traits.get_min_value() && v <= n->traits.get_max_value();
  } else {
    ok = false;
  }
  if (!ok) {
    request->send(400, "application/json", "{\"error\":\"bad request\"}");
    return;
  }
  // Entities are not thread-safe: apply on the main loop.
  this->defer([this, key, value]() { this->apply_(key, value); });
  request->send(200, "application/json", "{\"ok\":true}");
}

number::Number *NiceWeb::number_for_(const std::string &key) const {
  if (key == "niceness")
    return this->niceness_;
  if (key == "led")
    return this->led_;
  if (key == "night_start")
    return this->night_start_;
  if (key == "night_end")
    return this->night_end_;
  if (key == "pulse_coal")
    return this->pulse_coal_;
  if (key == "pulse_center")
    return this->pulse_center_;
  if (key == "pulse_super")
    return this->pulse_super_;
  if (key == "reset_hour")
    return this->reset_hour_;
  return nullptr;
}

void NiceWeb::set_number_(number::Number *n, float v) {
  auto call = n->make_call();
  call.set_value(v);
  call.perform();
}

void NiceWeb::apply_(const std::string &key, const std::string &value) {
  float v = 0;
  parse_float(value, v);
  if (key == "niceness" || key == "nudge") {
    float target = v;
    if (key == "nudge") {
      const float cur = this->niceness_->state;
      if (std::isnan(cur))
        return;
      target = cur + v;
    }
    target = std::max(-10.0f, std::min(10.0f, roundf(target)));
    this->next_source_ = SRC_WEB;
    this->set_number_(this->niceness_, target);
    this->next_source_ = SRC_OTHER;
  } else if (key == "zone") {
    if (!this->zone_->index_of(value).has_value())
      return;
    this->next_source_ = SRC_WEB;
    auto call = this->zone_->make_call();
    call.set_option(value);
    call.perform();
    this->next_source_ = SRC_OTHER;
  } else if (key == "tz") {
    if (!this->tz_select_->index_of(value).has_value())
      return;
    auto call = this->tz_select_->make_call();
    call.set_option(value);
    call.perform();
  } else if (number::Number *n = this->number_for_(key)) {
    this->set_number_(n, v);
  } else if (key == "hold") {
    if (value == "1") {
      this->hold_->turn_on();
    } else {
      this->hold_->turn_off();
    }
  } else if (key == "daily_reset") {
    if (value == "1") {
      this->daily_reset_->turn_on();
    } else {
      this->daily_reset_->turn_off();
    }
  } else if (key == "pin") {
    auto call = this->pin_text_->make_call();
    call.set_value(value);
    call.perform();
    ESP_LOGI(TAG, "Web PIN %s", value.empty() ? "cleared" : "changed");
  }
  this->build_state_();
}

}  // namespace esphome::nice_web
