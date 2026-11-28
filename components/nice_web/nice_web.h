#pragma once

#include <atomic>
#include <mutex>
#include <string>
#include <vector>

#include "esphome/core/component.h"
#include "esphome/core/preferences.h"
#include "esphome/components/web_server_base/web_server_base.h"
#include "esphome/components/number/number.h"
#include "esphome/components/select/select.h"
#include "esphome/components/switch/switch.h"
#include "esphome/components/text/text.h"
#include "esphome/components/time/real_time_clock.h"
#include "esphome/components/time/posix_tz.h"

namespace esphome::nice_web {

// Where a niceness change came from, as shown in the logbook.
enum Source : uint8_t { SRC_OTHER = 0, SRC_WEB = 1, SRC_BOOT = 2, SRC_RESET = 3 };

// One logbook entry. t is a UTC epoch, or (bit 31 set) seconds of uptime recorded before
// the clock was set; those are converted to epochs once the clock syncs.
struct LogEntry {
  uint32_t t;
  int8_t v;
  uint8_t src;
  uint8_t pad[2];
};

static constexpr size_t LOG_SIZE = 200;
static constexpr uint32_t LOG_MAGIC = 0x4E4C4F31;  // "NLO1"
static constexpr uint32_t PENDING = 0x80000000u;

struct LogStore {
  uint32_t magic;
  uint16_t head;   // index of the next write
  uint16_t count;  // entries in use, up to LOG_SIZE
  LogEntry e[LOG_SIZE];
};

class NiceWeb : public Component, public AsyncWebHandler {
 public:
  void set_niceness(number::Number *n) { this->niceness_ = n; }
  void set_zone(select::Select *s) { this->zone_ = s; }
  void set_led_brightness(number::Number *n) { this->led_ = n; }
  void set_night_start(number::Number *n) { this->night_start_ = n; }
  void set_night_end(number::Number *n) { this->night_end_ = n; }
  void set_pulse_coal(number::Number *n) { this->pulse_coal_ = n; }
  void set_pulse_center(number::Number *n) { this->pulse_center_ = n; }
  void set_pulse_super(number::Number *n) { this->pulse_super_ = n; }
  void set_assembly_hold(switch_::Switch *s) { this->hold_ = s; }
  void set_daily_reset(switch_::Switch *s) { this->daily_reset_ = s; }
  void set_reset_hour(number::Number *n) { this->reset_hour_ = n; }
  void set_pin_text(text::Text *t) { this->pin_text_ = t; }
  void set_timezone_select(select::Select *s) { this->tz_select_ = s; }
  void set_time(time::RealTimeClock *t) { this->time_ = t; }
  void set_page(const uint8_t *data, size_t len) {
    this->page_ = data;
    this->page_len_ = len;
  }
  void set_setup_page(const uint8_t *data, size_t len) {
    this->setup_page_ = data;
    this->setup_page_len_ = len;
  }
  void add_timezone(const time::ParsedTimezone &tz) { this->timezones_.push_back(tz); }

  // The request handler itself is registered from generated code, before any component's
  // setup(), so it comes ahead of the captive portal and ESPHome's web OTA handler.
  float get_setup_priority() const override { return setup_priority::WIFI - 1.0f; }
  void setup() override;
  void loop() override;
  void dump_config() override;
  // Firmware updates and restarts: save the logbook before the reboot.
  void on_shutdown() override;

  bool canHandle(AsyncWebServerRequest *request) const override;
  void handleRequest(AsyncWebServerRequest *request) override;
  // A refused firmware upload is streamed here and dropped.
  void handleUpload(AsyncWebServerRequest *request, const std::string &filename, size_t index, uint8_t *data,
                    size_t len, bool final) override {}

 protected:
  bool pin_matches_(AsyncWebServerRequest *request) const;
  bool locked_out_() const;
  void note_failure_();
  void handle_set_(AsyncWebServerRequest *request);
  void send_log_(AsyncWebServerRequest *request);
  void apply_(const std::string &key, const std::string &value);
  number::Number *number_for_(const std::string &key) const;
  void set_number_(number::Number *n, float v);
  void on_niceness_(float v);
  void add_entry_(int8_t v, uint8_t src);
  void build_state_();
  void apply_timezone_();
  void check_daily_reset_();

  number::Number *niceness_{nullptr};
  select::Select *zone_{nullptr};
  number::Number *led_{nullptr};
  number::Number *night_start_{nullptr};
  number::Number *night_end_{nullptr};
  number::Number *pulse_coal_{nullptr};
  number::Number *pulse_center_{nullptr};
  number::Number *pulse_super_{nullptr};
  switch_::Switch *hold_{nullptr};
  switch_::Switch *daily_reset_{nullptr};
  number::Number *reset_hour_{nullptr};
  text::Text *pin_text_{nullptr};
  select::Select *tz_select_{nullptr};
  time::RealTimeClock *time_{nullptr};
  const uint8_t *page_{nullptr};
  size_t page_len_{0};
  const uint8_t *setup_page_{nullptr};
  size_t setup_page_len_{0};
  std::vector<time::ParsedTimezone> timezones_;
  int applied_tz_{-1};

  // Shared with the HTTP server task; guarded by lock_.
  mutable std::mutex lock_;
  std::string state_json_;
  std::string timezones_json_;
  std::string pin_;
  LogStore log_{};

  // Main loop only.
  uint8_t next_source_{SRC_OTHER};
  bool clock_synced_{false};
  bool log_dirty_{false};
  int last_reset_key_{-1};  // day of year * 24 + hour of the last daily reset check that fired
  uint32_t last_state_ms_{0};
  uint32_t last_save_ms_{0};
  ESPPreferenceObject pref_;

  std::atomic<uint8_t> failures_{0};
  std::atomic<uint32_t> lockout_until_{0};
};

}  // namespace esphome::nice_web
