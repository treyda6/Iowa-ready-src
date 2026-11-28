---
title: Radio operations
slug: radio-operations
level: 2
minutes: 45
summary: "Using FRS, GMRS and ham radio well: procedures, nets, relays and signal plans."
objectives:
  - Choose the right radio service for a job and know the license rules.
  - Use clear radio procedure (call signs, plain language, brevity, listening first).
  - Pass a formal message accurately with a standard format.
  - Run or join a net, and use relays to extend range.
  - Build a radio signal plan with primary, alternate, contingency and emergency methods.
read:
  - frs-gmrs
  - ham-radio-basics
  - signal-plan
  - noaa-weather-radio
quiz:
  - q: "What is the first thing you should do before transmitting on a channel?"
    choices: ["Listen to make sure the channel is clear", "Press the button and talk", "Say 'over' three times", "Turn the power to maximum"]
    answer: 0
    why: "Listening first prevents you from stepping on someone else, possibly an emergency in progress. Listen, then key up, pause a half second, and speak."
  - q: "What's the national 2-meter FM simplex calling frequency for ham radio?"
    choices: ["146.520 MHz", "162.550 MHz", "462.675 MHz", "27.185 MHz"]
    answer: 0
    why: "146.520 MHz is the 2-meter calling frequency. 162.550 is a weather radio channel; 462.675 is GMRS channel 20; 27.185 is CB channel 19."
  - q: "Which statement about radio 'privacy codes' on FRS and GMRS is true?"
    choices: ["They only filter what you hear; anyone can still hear you", "They encrypt your conversation", "They make your radio louder", "They're required by law"]
    answer: 0
    why: "CTCSS and DCS tones just mute traffic without the matching tone on your end. They provide zero privacy. Never say anything you wouldn't want a stranger to hear."
  - q: "In radio procedure, what's the right way to call another station?"
    choices: ["Their name or call sign, then yours: 'Base, this is Truck 2'", "Your name only", "'Hello, is anyone there?' repeatedly", "Start talking with your message"]
    answer: 0
    why: "'Who you're calling, this is who you are' lets the other station know the message is for them before you start."
  - q: "What is a net?"
    choices: ["A scheduled, organized on-air meeting run by a net control station that controls who talks when", "A type of antenna", "An internet connection", "A radio license"]
    answer: 0
    why: "Nets keep busy channels orderly in an emergency. Net control takes check-ins, assigns traffic and keeps a log. ARES groups run practice nets regularly."
  - q: "When may an unlicensed person legally transmit on ham frequencies?"
    choices: ["In a true emergency with immediate threat to life or property when no other means of communication is available", "Anytime they own a radio", "Never under any circumstances", "Only on weekends"]
    answer: 0
    why: "FCC rules (47 CFR 97.403) allow any means necessary to communicate in an immediate emergency when normal communication isn't available. It's not a loophole for regular use."
  - q: "What does PACE stand for in a communications plan?"
    choices: ["Primary, Alternate, Contingency, Emergency", "Power, Antenna, Channel, Equipment", "Please Answer Calls Early", "Plan, Act, Check, Evaluate"]
    answer: 0
    why: "A PACE plan lists four ways to communicate, in order. If cell texting fails, everyone knows to try GMRS, then a ham relay, then a physical meeting point, for example."
  - q: "Your handheld can't reach home from 6 miles away. What's the best way to extend range without more power?"
    choices: ["Get higher, use a better antenna, or relay through a station in between", "Shout louder into the radio", "Turn on a privacy code", "Hold the radio sideways"]
    answer: 0
    why: "VHF and UHF radios mostly work by line of sight. Height and a good antenna make a bigger difference than power. A relay station or repeater in the middle can bridge the gap."
scenarios:
  - title: Writing the neighborhood PACE plan
    setup: |
      You're organizing communications for 12 households on two rural roads near Decorah after a derecho showed how fast cell service fails. People have a mix of gear: most have phones, five households have FRS/GMRS handhelds, one neighbor is a licensed General-class ham with a base station, and the church 2 miles away has a generator. The terrain is hilly with wooded valleys.
    ask: |
      Write a PACE plan, a check-in schedule and the rules you'll give everyone.
    model: |
      **PACE:**

      - **Primary:** text messages (group text) while cell service works.
      - **Alternate:** GMRS/FRS on an agreed channel and privacy code (e.g. GMRS channel 17, with channel 20 as backup). Encourage one GMRS license per household ($35, no test, covers family) to use higher power and a repeater if one is available.
      - **Contingency:** the ham neighbor as a relay to the outside world: he can reach county ARES nets and pass health-and-welfare messages to family elsewhere. He also monitors the GMRS channel at set times.
      - **Emergency:** physical runner to the church (which has a generator and is a known meeting point), and a sign-up board there. Agreed signal: a white cloth on the mailbox means "we're OK," red means "need help."

      **Check-in schedule:** during an emergency, a roll-call net on the GMRS channel at 8 AM and 6 PM, run by a designated net control (with a backup). Each household answers with name and status (OK, need help, need supplies).

      **Terrain:** hilly with valleys means handhelds won't reach everyone. Identify which houses on high ground can relay, and test it.

      **Rules for everyone:**

      - Listen before you talk. Keep messages short. Plain language, no codes.
      - Emergencies (life-threatening) take priority: say "Emergency" and everyone else stops.
      - No sensitive info on the air (when houses are empty, where supplies are kept).
      - Batteries: keep spares or a way to recharge.
      - Practice: a monthly 10-minute test net on the first Sunday.
    points:
      - Has four distinct layers (primary, alternate, contingency, emergency)
      - Assigns specific channels and backups
      - Uses the ham operator as a relay to outside help or ARES
      - Includes a non-radio fallback (runner, meeting point, visual signals)
      - Sets a check-in schedule with a net control and backup
      - Accounts for hilly terrain with relays or high-ground stations
      - Sets simple radio rules including priority for emergencies and no sensitive information on air
      - Includes regular practice
  - title: Passing the medical message
    setup: |
      During a flood in Cedar Rapids, you're at a shelter as a volunteer radio operator. The shelter nurse hands you a note: "Need 2 more cots and insulin for a diabetic patient, Mrs. Garcia, age 74, Humalog, ASAP, also we're running low on bottled water maybe 1 day left." You need to send it to the county EOC over a busy net.
    ask: |
      Rewrite the message for clear radio transmission and describe how you'll send it on the net.
    model: |
      **Rewritten message (short, prioritized, in plain language, minimum personal info on the air):**

      "PRIORITY. From: Westside Shelter (or the shelter's name). To: County EOC. Request one: insulin, Humalog, for one adult patient, needed within 4 hours. Request two: two cots. Request three: bottled water, current supply 1 day for 85 people. Point of contact: shelter nurse [name], at the shelter. Time: 1430."

      **Why:** priority first, then the most urgent need. Patient's full name and age don't need to go over open air; the EOC can get details by phone or runner. Numbers are specific. Use a standard form (like the ICS-213 general message form) if the net uses it.

      **Sending it on the net:**

      1. Listen for a break; when net control asks for traffic, check in: "Net control, this is [call sign], Westside Shelter, with one priority message for the EOC."
      2. Wait to be called. Read the message at a pace slow enough to write down. Spell unusual words using the phonetic alphabet (Humalog: Hotel Uniform Mike Alpha Lima Oscar Golf).
      3. Ask for a readback of key items, or confirm the receiving station says "Roger, copied."
      4. Log the time sent and who received it.
    points:
      - Puts the priority and most urgent need first
      - Uses specific numbers and a needed-by time
      - Leaves out unnecessary personal details on the open air
      - Checks in with net control and waits to be called
      - Spells unusual words phonetically
      - Confirms receipt (readback or acknowledgment)
      - Logs the message
drills:
  - "Study for and pass the Technician ham license exam. It's 35 questions; many people pass after a few weeks of study."
  - "Check in to your county ARES net or a local repeater net once a week for a month."
  - "Run a family radio drill: two people walk in different directions with FRS/GMRS radios and note where they lose contact. Mark it on a map."
  - "Memorize the NATO phonetic alphabet (Alpha, Bravo, Charlie...)."
sources:
  - name: "FCC: General Mobile Radio Service (GMRS)"
    url: https://www.fcc.gov/wireless/bureau-divisions/mobility-division/general-mobile-radio-service-gmrs
    license: Public domain (US government)
  - name: "FCC: Family Radio Service (FRS)"
    url: https://www.fcc.gov/wireless/bureau-divisions/mobility-division/family-radio-service-frs
    license: Public domain (US government)
  - name: "47 CFR 97.403: Safety of life and protection of property"
    url: https://www.ecfr.gov/current/title-47/chapter-I/subchapter-D/part-97/subpart-E/section-97.403
    license: Public domain (US government)
  - name: "ARRL: Getting Licensed"
    url: https://www.arrl.org/getting-licensed
    license: Public information (cited, not copied)
  - name: "ARRL Iowa Section"
    url: https://www.arrl-iowa.org/
    license: Public information (cited, not copied)
reviewed: 2026-11-28
---

Owning a radio and communicating well with it are different skills. In a real emergency, channels get crowded, people talk over each other, messages get garbled, and batteries die. This chapter turns radio gear into a working communications system.

## Picking the right service

| Service | License | Typical range | Best for |
| --- | --- | --- | --- |
| **FRS** | None | Under a mile in town, a few miles in open country | Family and neighbors close by |
| **GMRS** | $35 FCC license, no test, covers family | A few miles; 20+ via repeaters | Neighborhood networks, vehicles |
| **CB** | None | A few miles (more with good antennas and conditions) | Truckers, highways, rural areas |
| **Ham (amateur)** | Exam (Technician to start) | Local repeaters 20 to 50 miles; HF bands across the country | Emergency nets, long distance, ARES |
| **NOAA Weather Radio** | Receive only | Varies by transmitter | Warnings |

## Radio procedure

- **Listen first.** Never key up over someone.
- **Think, then talk.** Know what you'll say before you press the button.
- **Press, pause, then speak**, so your first word isn't cut off.
- **Call format:** "[Who you're calling], this is [you]." Wait for an answer.
- **Short and plain:** no codes, no "10-4" confusion. Plain English.
- **End clearly:** "Over" if you expect a reply, "Out" if you're done, or just your call sign for hams.
- **Emergency priority:** saying "Emergency" or "Priority" means everyone else stops.
- **Nothing private:** all of these services can be heard by anyone.

## The phonetic alphabet

Use it for names, call signs, street names and medicines: Alpha, Bravo, Charlie, Delta, Echo, Foxtrot, Golf, Hotel, India, Juliett, Kilo, Lima, Mike, November, Oscar, Papa, Quebec, Romeo, Sierra, Tango, Uniform, Victor, Whiskey, X-ray, Yankee, Zulu.

## Passing a formal message

Emergency groups use a standard format (such as the ICS-213 general message form or ARRL radiogram). The key parts:

1. **Precedence** (emergency, priority, routine)
2. **From and to**
3. **The message**, short and specific, with numbers
4. **Time**, and who to contact

Ask for a **readback** on anything critical (medicine names, addresses, numbers).

## Nets

A **net** is an organized on-air meeting. **Net control** runs it: opens the net, takes check-ins in order, assigns messages ("traffic"), and keeps a log. In Iowa, ARES groups and many counties run weekly practice nets on local repeaters. Joining one is the best way to learn.

## Extending range

VHF and UHF radios (FRS, GMRS, most ham handhelds) work mostly by line of sight. To reach farther:

- **Get high:** a hilltop, a second story, a grain bin ladder (safely).
- **Better antenna:** a vehicle or roof antenna beats a handheld's rubber antenna by a lot.
- **Repeaters:** GMRS and ham repeaters on towers retransmit your signal widely.
- **Relays:** a station in the middle passes messages along.

## A PACE plan

- **P**rimary: the normal way (cell texting).
- **A**lternate: the first backup (GMRS on channel X).
- **C**ontingency: the next (ham relay, a different channel, a repeater).
- **E**mergency: the last resort (runner, meeting point, visual signals).

Write channels, check-in times, net control, and phone numbers on a card for every person. Practice monthly.
