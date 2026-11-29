# Security

The Nice-O-Meter is a toy on your home network. Its protections are sized for that:

- **Web PIN:** changes on the web page need a 4-8 digit PIN, checked on the gauge, with a
  one-minute lockout after five wrong tries. It travels over plain HTTP, so it keeps children
  honest rather than stopping an attacker on your network.
- **Home Assistant API:** encrypted with a key Home Assistant sets when it adopts the gauge.
  Until then the API is unencrypted, and adoption is only possible for 30 minutes after power-on.
- **Network firmware updates:** the public kit accepts ESPHome updates without a password, since
  a password shipped in public firmware would be shared by every gauge. Build
  [your own config](docs/firmware.md#your-own-config) with an OTA password to close this.
- **Setup network:** open, during the setup window only (and as ESPHome's fallback on a gauge
  added to Home Assistant). Firmware uploads there need the web PIN.

Do not expose the gauge to the internet with port forwarding.

## Reporting a vulnerability

Report it privately through
[GitHub's private vulnerability reporting](https://github.com/mitchtech/naughty-nice-meter/security/advisories/new),
not in a public issue. Expect a reply within a week. Fixes ship as a new release, which
Home Assistant offers through the gauge's update entity.

Only the latest release is supported.
