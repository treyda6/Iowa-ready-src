---
title: Off-grid power
slug: power-systems
level: 2
minutes: 45
summary: Sizing generators, batteries and solar for what you actually need, and doing it safely.
objectives:
  - Do a basic power budget in watts and watt-hours.
  - Size a generator for running and starting loads.
  - Connect a generator safely and explain why backfeeding kills.
  - Choose between portable power stations, batteries and solar for different jobs.
  - Store and manage fuel for a long outage.
read:
  - generator-safety
  - batteries
  - solar-basics
  - carbon-monoxide
quiz:
  - q: "A 100-watt device running for 5 hours uses how much energy?"
    choices: ["500 watt-hours", "20 watt-hours", "105 watt-hours", "100 watt-hours"]
    answer: 0
    why: "Watts are the rate; watt-hours are the total. 100 W × 5 h = 500 Wh. A 1,000 Wh power station could run it for about 8 to 9 hours after inverter losses."
  - q: "Why does a refrigerator need a bigger generator than its label 'running watts' suggests?"
    choices: ["Its compressor motor draws two to three times as much power for a second or two when it starts", "Fridges are inefficient", "Generators lose power in the cold", "It doesn't"]
    answer: 0
    why: "Motors (fridges, freezers, well pumps, furnace blowers, sump pumps) have a starting or surge load. Size the generator so it can handle the biggest starting load plus everything else that's running."
  - q: "What is backfeeding, and why is it dangerous?"
    choices: ["Plugging a generator into a house outlet with a double-male cord; it can energize the power lines and electrocute line workers, and start fires", "Running a generator backwards", "Charging a battery too fast", "Feeding solar power to the grid legally"]
    answer: 0
    why: "A generator connected without a transfer switch or interlock can send power out through your meter onto lines that crews believe are dead. It can also overload wiring. Use a transfer switch, an interlock installed by an electrician, or extension cords."
  - q: "Which is the safest way to run a sump pump, fridge and a few lights from a portable generator?"
    choices: ["Heavy-duty outdoor extension cords from the generator to each appliance, or a transfer switch installed by an electrician", "A cord into the dryer outlet", "Running the generator inside the garage with the door up", "Light-duty indoor cords"]
    answer: 0
    why: "Rated outdoor cords sized for the load, or a professionally installed transfer switch or interlock, are the safe options."
  - q: "A portable power station (big lithium battery with an inverter) is best for:"
    choices: ["Quiet, indoor-safe power for small loads like phones, lights, CPAP machines, radios and fans", "Running central air conditioning for days", "Heating a house", "Running a well pump all week"]
    answer: 0
    why: "They produce no fumes and can be used indoors, but their capacity is limited. Recharge them from a generator, a car or solar panels."
  - q: "How should you store gasoline for a generator?"
    choices: ["In approved containers, outside the living space, with fuel stabilizer, rotated every few months", "In milk jugs in the basement", "In the house near the furnace", "Untreated for years"]
    answer: 0
    why: "Untreated gas goes stale in months, gumming up carburetors. Stabilizer extends that to around a year or more. Store it in a detached shed or well-ventilated area away from ignition sources."
  - q: "What's the most important thing to install in the house when you use a generator?"
    choices: ["Working battery carbon monoxide alarms", "A bigger fuse", "A surge protector", "A thermostat"]
    answer: 0
    why: "Generator CO can drift into the house through windows, vents and gaps even from outside. CO alarms are your only warning."
  - q: "On a winter day in Iowa, how much energy might a 100-watt solar panel produce?"
    choices: ["Roughly 200 to 300 watt-hours on a clear day, much less when cloudy or covered with snow", "100 watt-hours per hour all day", "1,000 watt-hours", "None at all"]
    answer: 0
    why: "A panel's rating is its output in ideal full sun. Iowa winter days are short with low sun, so expect only a few 'peak sun hours'. Snow on the panel stops output entirely."
scenarios:
  - title: Sizing the backup
    setup: |
      You live in a Cedar Falls ranch house with a basement. In a summer outage, you want to run: refrigerator (150 running watts, about 600 starting), chest freezer (100 running, about 400 starting), sump pump (800 running, about 1,600 starting), a box fan (75 W), LED lights (40 W total), phone and laptop charging (100 W). The furnace and AC are not needed in summer. You're considering a 3,500-running-watt (4,000 starting) portable generator.
    ask: |
      Is the generator big enough? Show your math. How will you connect it, where will you run it, and how much fuel will you need for a 4-day outage?
    model: |
      **Running load if everything runs at once:** 150 + 100 + 800 + 75 + 40 + 100 = **1,265 W**.

      **Worst-case starting moment:** the biggest motor (sump pump) starts while everything else is running: 1,265 − 800 + 1,600 = **2,065 W**. If the fridge and freezer happen to start at the same moment too, it's higher, but still well under 4,000.

      **Verdict:** a 3,500/4,000 W generator is comfortably big enough, with room to spare for a window AC unit or a microwave used briefly.

      **Connection:** heavy-duty outdoor extension cords (12-gauge for the sump pump), each running to one appliance, or better, a transfer switch or interlock installed by a licensed electrician. Never a double-male cord into an outlet.

      **Location:** outside, at least 20 feet from the house, exhaust pointing away from windows and doors, on level ground, protected from rain by an open-sided cover. CO alarms on every level of the house.

      **Fuel:** a typical 3,500 W generator burns about 0.2 to 0.3 gallons per hour at a light load. Running it 12 hours a day (and off at night, with the fridge and freezer kept closed): about 3 gallons a day, **roughly 12 gallons for 4 days**. Store in approved cans with stabilizer in a detached shed. Refuel only when the generator is off and cool.

      **Smart use:** run it in blocks (for example, 2 hours on, 1 hour off for the fridge and freezer), and keep the sump pump on whenever it's raining.
    points:
      - Adds up the running watts correctly (about 1,265 W)
      - Accounts for starting surge of the biggest motor
      - Concludes the generator is adequate, with reasons
      - Connects safely with heavy-duty cords or a transfer switch, never backfeeding
      - Runs it outside at least 20 feet away, with CO alarms inside
      - Estimates fuel use and total fuel for 4 days
      - Mentions safe fuel storage and refueling only when cool
  - title: The CPAP and the quiet night
    setup: |
      Your father lives with you in a Des Moines apartment. He uses a CPAP machine at night (about 40 watts without the heated humidifier). Generators aren't allowed on the apartment balcony. An ice storm may knock power out for 3 nights.
    ask: |
      Design a power plan for his CPAP for 3 nights, without a generator.
    model: |
      **Energy needed:** 40 W × 8 hours = 320 Wh per night. Three nights = about 960 Wh. Add about 15 to 20% for inverter losses: around **1,100 to 1,200 Wh**.

      **Options:**

      - **A portable power station of about 1,000 to 1,500 Wh,** fully charged before the storm. Better still, run the CPAP through a **DC adapter** from the manufacturer, which avoids inverter losses and can nearly double runtime.
      - **Turn off the heated humidifier** during an outage; it can use several times more power than the CPAP itself.
      - **Recharge during the day:** in a car (with the engine running outside, not in a closed garage), at a library, warming center or friend's house with power, or from solar panels on a window or balcony if allowed.
      - **Backup:** a CPAP-specific battery pack from the manufacturer.

      **Plan B:** know where the nearest warming center or hospital is, and talk with his doctor about how risky a missed night or two would be for him.

      **Before the storm:** charge everything, test the power station with the CPAP for a full night, and keep a list of local places with power.
    points:
      - Calculates nightly energy need (about 320 Wh)
      - Accounts for multiple nights and inverter losses
      - Chooses a power station of adequate capacity
      - Turns off the humidifier or uses a DC adapter to save power
      - Has a way to recharge during the day
      - Tests the setup before the storm
      - Has a Plan B (warming center, doctor's advice)
drills:
  - "Walk through your house and list what you'd want powered in a 3-day outage. Look up each item's running watts (on the label) and starting watts for motors. Add them up."
  - "If you own a generator: start it every month and run it under load for 20 minutes. Check oil. Add stabilizer to fuel."
  - "Charge a power bank and run a lamp, radio or fan from it overnight. Note how long it lasts."
sources:
  - name: "OSHA: Portable Generator Safety"
    url: https://www.osha.gov/sites/default/files/publications/OSHA3286.pdf
    license: Public domain (US government)
  - name: "Ready.gov: Power Outages"
    url: https://www.ready.gov/power-outages
    license: Public domain (US government)
  - name: "US Department of Energy: Solar and Resilience Basics"
    url: https://www.energy.gov/cmei/systems/solar-and-resilience-basics
    license: Public domain (US government)
  - name: "CDC: Carbon Monoxide Poisoning Basics"
    url: https://www.cdc.gov/carbon-monoxide/about/index.html
    license: Public domain (US government)
reviewed: 2026-11-28
---

Most power planning goes wrong one of two ways: people buy too little and can't run the well pump, or they buy a huge generator and can't keep it fed. The fix is to start with what you actually need, in numbers.

## Watts and watt-hours

- **Watts (W)** measure how fast a device uses power right now.
- **Watt-hours (Wh)** measure total energy over time: watts × hours.
- **Starting (surge) watts:** motors draw two to three times their running watts for a moment when they start.

Find watts on the label or in the manual. If only amps are listed, watts ≈ volts × amps (120 V in most outlets).

## A power budget

List what you need, by priority:

| Priority | Typical items | Running W | Starting W |
| --- | --- | --- | --- |
| Life safety | Medical devices (CPAP, oxygen concentrator), sump pump, well pump | 40 to 1,000+ | Well and sump pumps 2 to 3× |
| Food | Fridge, freezer | 100 to 200 each | 400 to 800 |
| Heat | Gas furnace blower (furnace needs electricity) | 300 to 800 | 2× |
| Comfort and information | Lights, fans, phone chargers, radio, TV, router | 5 to 150 | none |

Then decide what runs **at the same time** and for **how long**.

## Generators

- **Size:** total running watts of what runs at once, plus the starting surge of the biggest motor.
- **Inverter generators** are quieter, more fuel efficient and safe for electronics, but usually smaller.
- **Connection:** a transfer switch or interlock installed by a licensed electrician lets you power house circuits safely. Otherwise, use heavy-duty outdoor cords to each appliance.

:::danger
Never backfeed a house through an outlet with a "suicide cord" (double-male plug). It can electrocute utility line workers and neighbors, and it can burn your house down. It is also illegal.
:::

- **Location:** outside only, at least 20 feet from the house, exhaust away from openings. Never in a garage, basement, porch or crawl space.
- **Fuel:** a mid-size portable burns roughly 0.2 to 0.5 gallons per hour depending on load. Store gasoline in approved cans, with stabilizer, away from the house; rotate it into your car every few months.

## Batteries and power stations

Lithium power stations (with built-in inverters) and simple USB power banks are quiet and fume-free, so they're safe indoors. They are ideal for phones, lights, radios, fans and CPAP machines. Their limit is capacity: a 1,000 Wh unit runs a 100 W load for about 8 to 9 hours.

Lead-acid deep-cycle batteries are cheaper per watt-hour but heavy, should not be drained below about half, and some types vent hydrogen while charging (ventilate them).

## Solar

A solar panel's watt rating is what it makes in perfect full sun. Real daily output is the rating times the number of **peak sun hours**: in Iowa, roughly 4 to 5 in summer and 2 to 3 in winter. So a 200 W panel might give 800 to 1,000 Wh on a good summer day and a few hundred in December.

Solar pairs best with batteries, to recharge a power station or a battery bank for small loads. Running a whole house on solar during an outage needs a grid-tied system with batteries and special equipment designed to "island" safely; most grid-tied solar systems shut off during an outage on purpose.

## Strategy for a long outage

- Run the generator in **blocks**: fridge and freezer a few hours on, a few off, kept closed in between.
- Charge everything (power stations, phones, lights) while it runs.
- Turn off what you don't need: phantom loads add up.
- Keep CO alarms working, and refuel only with the engine off and cool.
