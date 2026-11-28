---
title: FRS and GMRS radio channels
slug: frs-gmrs
area: comms
state: general
summary: FRS walkie-talkies need no license. GMRS radios are more powerful and need a simple $35 FCC license that covers your whole family.
tags: [frs, gmrs, walkie talkie, channels, frequencies, family radio, repeater]
essential: true
level: basic
sources:
  - name: "FCC: Family Radio Service (FRS)"
    url: https://www.fcc.gov/wireless/bureau-divisions/mobility-division/family-radio-service-frs
    license: Public domain (US government)
  - name: "FCC: General Mobile Radio Service (GMRS)"
    url: https://www.fcc.gov/wireless/bureau-divisions/mobility-division/general-mobile-radio-service-gmrs
    license: Public domain (US government)
  - name: "47 CFR Part 95 Subpart B and E (eCFR)"
    url: https://www.ecfr.gov/current/title-47/chapter-I/subchapter-D/part-95
    license: Public domain (US government)
reviewed: 2026-11-27
---

FRS and GMRS share the same 22 channels. The difference is power and licensing.

- **FRS** (Family Radio Service): small walkie-talkies, no license, up to 2 watts. Range is usually under a mile, and a few miles in open country.
- **GMRS** (General Mobile Radio Service): higher power (up to 50 watts on some channels), detachable antennas and repeaters. You need an FCC license: no test, **$35 for 10 years**, and it covers your immediate family.

## Channel chart

| Ch | Frequency (MHz) | FRS max power | GMRS max power |
| --- | --- | --- | --- |
| 1 | 462.5625 | 2 W | 5 W |
| 2 | 462.5875 | 2 W | 5 W |
| 3 | 462.6125 | 2 W | 5 W |
| 4 | 462.6375 | 2 W | 5 W |
| 5 | 462.6625 | 2 W | 5 W |
| 6 | 462.6875 | 2 W | 5 W |
| 7 | 462.7125 | 2 W | 5 W |
| 8 | 467.5625 | 0.5 W | 0.5 W |
| 9 | 467.5875 | 0.5 W | 0.5 W |
| 10 | 467.6125 | 0.5 W | 0.5 W |
| 11 | 467.6375 | 0.5 W | 0.5 W |
| 12 | 467.6625 | 0.5 W | 0.5 W |
| 13 | 467.6875 | 0.5 W | 0.5 W |
| 14 | 467.7125 | 0.5 W | 0.5 W |
| 15 | 462.5500 | 2 W | 50 W |
| 16 | 462.5750 | 2 W | 50 W |
| 17 | 462.6000 | 2 W | 50 W |
| 18 | 462.6250 | 2 W | 50 W |
| 19 | 462.6500 | 2 W | 50 W |
| 20 | 462.6750 | 2 W | 50 W |
| 21 | 462.7000 | 2 W | 50 W |
| 22 | 462.7250 | 2 W | 50 W |

GMRS repeaters listen 5 MHz higher (467.550 to 467.725 MHz) on channels 15 to 22 and retransmit on the main frequency, which can extend range to 20 miles or more.

## Privacy codes are not private

"Privacy codes" (CTCSS and DCS tones) only stop you from hearing other people. Anyone can still hear you. Agree on a channel **and** a code with your family, and do not share sensitive details.

:::tip
Many groups use **channel 3** as an informal emergency and neighborhood channel, and many GMRS users monitor **channel 20** (462.675 MHz) for travel and emergency calls. Agree on one primary and one backup channel in your [family signal plan](topic:signal-plan).
:::
