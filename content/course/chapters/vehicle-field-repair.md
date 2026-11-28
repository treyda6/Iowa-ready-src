---
title: Keeping vehicles running
slug: vehicle-field-repair
level: 4
minutes: 50
summary: Field diagnosis and repair without a shop, protecting vehicles and spare parts from an EMP, and making fuel last when the pumps stop.
objectives:
  - Diagnose a no-start or a breakdown with the fuel, spark, air and crank method, and by reading smoke, smells, sounds and fluids.
  - Fix the common roadside failures well enough to get home safely.
  - Explain what an EMP and a solar storm can and cannot do to vehicles, and harden a household's vehicles sensibly.
  - Build and test a Faraday container for spare electronics and parts.
  - Move fuel safely, calculate range honestly, and ration fuel in a long outage.
read:
  - roadside-repairs
  - vehicle-diagnosis
  - emp-and-vehicles
  - faraday-protection
  - fuel-transfer-range
  - fuel-storage
quiz:
  - q: "You turn the key and hear a single click. The dash lights come on but the engine doesn't crank. What do you check first?"
    choices: ["The battery terminals for corrosion or looseness, then the battery charge", "The spark plugs", "The fuel filter", "The air filter"]
    answer: 0
    why: "No crank means the starter isn't getting enough current. Loose or corroded terminals and a weak battery are the usual causes, and both are fixable on the roadside. Spark, fuel and air only matter once the engine cranks."
  - q: "The engine cranks normally but won't start. You smell strong raw gasoline at the tailpipe. What does that suggest?"
    choices: ["Fuel is arriving but not burning, so look at spark (or flooding)", "There's no fuel at all", "The battery is dead", "The starter has failed"]
    answer: 0
    why: "Fuel smell with no start points away from the fuel system and toward ignition or a flooded engine. No fuel smell at all would point toward the fuel pump, its fuse or relay, or an empty tank."
  - q: "The check-engine light starts **flashing** while you drive. What should you do?"
    choices: ["Slow down and stop soon; a severe misfire can overheat the catalytic converter", "Ignore it until the next oil change", "Speed up to clear it", "Disconnect the battery while driving"]
    answer: 0
    why: "A steady check-engine light usually means get it checked soon. A flashing one means a severe misfire is dumping unburned fuel into the exhaust, which can overheat the converter and even start a fire."
  - q: "Which puddle color means you should not drive the car at all?"
    choices: ["Light yellow to brown, very slick, near a wheel (brake fluid)", "Clear water under the front passenger side", "Blue washer fluid", "A few drops of brown oil"]
    answer: 0
    why: "Clear water is usually AC condensation, and a few drops of oil or washer fluid aren't urgent. Leaking brake fluid can leave you without brakes."
  - q: "What does a severe solar (geomagnetic) storm do to a car that is parked or being driven?"
    choices: ["Essentially nothing directly; the danger is to the power grid, so fuel pumps and signals may fail", "Destroys the engine computer", "Drains the battery", "Melts the wiring"]
    answer: 0
    why: "Solar storms induce currents in very long conductors like power lines. Cars are far too small to be affected. A high-altitude nuclear EMP is different because of its fast E1 pulse."
  - q: "In the EMP Commission's tests of running cars, what generally happened?"
    choices: ["A few stalled and most of those restarted; many had minor glitches; none were damaged with the engine off", "Every car was permanently disabled", "Nothing at all happened to any car", "Only diesel trucks stopped"]
    answer: 0
    why: "Testing showed vehicles were more robust than popular fiction suggests, with the caveats that testing stopped at the first sign of effects and the vehicles tested were 1986 to 2002 models."
  - q: "What is the single most important thing that makes a Faraday container work?"
    choices: ["Continuous metal on every side, including a lid with metal-to-metal contact all the way around", "Very thick steel", "Being grounded to a water pipe", "Being made of copper"]
    answer: 0
    why: "Gaps and slots let energy in. Thickness matters little, and grounding isn't needed for a small container. Line the inside so nothing touches the metal walls."
  - q: "What's the safe way to move gasoline from a lawn tractor into a can?"
    choices: ["A hand transfer pump or shaker siphon, outdoors, with the can on the ground", "Start the siphon by mouth", "Pour it from the tank while the engine is hot", "Do it in the garage with the door closed to keep dust out"]
    answer: 0
    why: "Mouth-siphoning can put fuel in your lungs and cause a deadly chemical pneumonia. Work outdoors, away from flame, with the can on the ground to discharge static."
  - q: "Your car gets 24 mpg on the highway. You have 8 gallons and need to drive 170 miles in winter with a loaded car (about 15% worse). Can you make it with a 50-mile reserve?"
    choices: ["No. About 163 miles of range, short of 220 with reserve and even short of the trip", "Yes, easily: 192 miles", "Yes, exactly", "There's no way to estimate this"]
    answer: 0
    why: "24 × 0.85 ≈ 20.4 mpg; 8 × 20.4 ≈ 163 miles. That's short of the 170-mile trip, let alone the reserve. Slowing to 55 mph, shedding weight, or carrying one more can changes the answer."
scenarios:
  - title: Dead on a gravel road
    setup: |
      It's a gray March afternoon, 38°F, and you're driving home to Grinnell on a county gravel road after visiting a farm. Your 2011 sedan sputters, the battery light comes on, and over the next few minutes the dash lights dim and the radio cuts out. You pull over. The engine stalls and now only clicks. There's a faint squeal you noticed this morning at startup. You have one bar of cell signal, a jump pack in the trunk, a basic tool kit, a headlamp, and 22 miles to home. Sunset is in 90 minutes.
    ask: |
      What failed, what can you do about it here, and how do you get home safely?
    model: |
      **Diagnosis:** the morning squeal plus the battery light, then everything electrical fading, means the **charging system** quit, most likely a slipping or broken **serpentine belt** or the alternator itself. The car ran on battery alone until the battery was drained. The click now is a dead battery, not a starter problem.

      **Check (engine off, hood up):**

      - Is the belt there? If it's gone or shredded, check the routing diagram: does it also drive the **water pump**? If yes, the engine will overheat within minutes of restarting.
      - Battery terminals tight and clean.

      **Options:**

      1. **Belt intact and tight, so the alternator is the likely problem:** jump with the pack, turn off every electrical load (radio, blower, heated seats, rear defrost; lights only as required for safety), and drive straight home. A charged battery alone usually gives 30 to 60 minutes, which may or may not cover 22 miles of gravel. If the car dies again, you'll be on foot or calling, so know which it will be before you set off.
      2. **Belt gone but it doesn't drive the water pump:** same as above, but watch the temperature gauge too.
      3. **Belt gone and it drives the water pump:** don't drive more than a mile or two at a time; you'll cook the engine. Use the bar of signal now to call someone to pick you up or to text your location, before the phone dies.

      **Safety:** you have 90 minutes of light and it's cold. Decide quickly. Text your exact location (road names, the nearest farm address) while you have signal. If you end up waiting, stay with the car, put on every layer, and don't start walking 22 miles at dusk in 38°F on gravel without a plan.
    points:
      - Connects the squeal, battery light and fading electrics to a charging-system failure
      - Recognizes the clicking is a drained battery, not a bad starter
      - Checks the belt and whether it drives the water pump
      - Jumps the car and cuts electrical load to stretch battery time
      - Uses the cell signal immediately to share an exact location
      - Considers daylight, temperature and staying with the car if it can't move
  - title: The fuel picture after the grid fails
    setup: |
      A severe solar storm has damaged transformers across the upper Midwest. Officials say power in your part of Cedar Rapids may take weeks to restore. Stations are closed. Your household has: a 2018 SUV (19 mpg, half a tank of a 19-gallon tank), a 2006 pickup (16 mpg, full 26-gallon tank), 15 gallons of stabilized gas in three cans in the detached garage, a 5,500-watt generator that burns about 0.6 gallons an hour at half load, and a riding mower with 2 gallons in it. Your elderly mother lives in Marion, about 8 miles away, and needs a check-in every two days. Your family in Des Moines (130 miles) has asked you to come stay.
    ask: |
      Build a fuel plan for the next three weeks: what you'll run, how much it costs in fuel, and whether going to Des Moines makes sense.
    model: |
      **Inventory:** SUV 9.5 gal, pickup 26 gal, cans 15 gal, mower 2 gal. **Total about 52 gallons.** The cars still run; this is a grid event, not a vehicle event.

      **Generator:** running it all day burns 14+ gallons a day and would empty everything in under 4 days. Instead run it **about 3 hours a day** (morning and evening) for the freezer, fridge, sump and charging: about **2 gallons a day, 40 gallons for 3 weeks.** That's most of your fuel, so look for savings: consolidate food, cook with a camp stove, charge from car batteries while driving anyway.

      **Check-ins on Mom:** 16 miles round trip in the SUV (19 mpg) is under a gallon. Every two days for 3 weeks is about **10 trips, 8 to 9 gallons.** Better: bring her to your house, which saves the fuel and a worry, or arrange a neighbor near her.

      **Des Moines:** 130 miles in the SUV is about 7 gallons one way at 19 mpg, more if loaded. Possible, but ask: is the grid up there? If the storm damage is regional, you'd be trading a known house with fuel and supplies for someone else's house with neither. If Des Moines has power, going **once**, early, with Mom, before fuel gets scarcer, can be the best plan. Decide within the first few days, not after you've burned your fuel.

      **Rules for the household:** one "fuel car" (the SUV, better mpg); the pickup's tank is the reserve; log every gallon; don't advertise the generator or the fuel. Keep at least enough fuel in reserve for one emergency trip to a hospital (St. Luke's or Mercy is a few miles).
    points:
      - Totals all fuel on hand, including vehicle tanks and equipment
      - Recognizes the vehicles still work after a solar storm; the problem is fuel and the grid
      - Calculates that continuous generator use would burn through fuel in days
      - Sets a limited generator schedule with a fuel estimate
      - Costs out the check-ins and considers bringing Mom in instead
      - Weighs Des Moines on whether that area has power, and decides early
      - Keeps a reserve for a medical emergency, logs fuel, and keeps quiet about supplies
drills:
  - "Plug a nail hole in a scrap tire (ask a tire shop for an old one), then inflate it and check for leaks with soapy water."
  - "Change a tire on your own car in your driveway, timed, using only what's in the car. Note anything missing."
  - "Find every fuse box in your car, take a photo of each fuse chart, and save the photos offline."
  - "Do a 'cold start' listening exercise: turn the key to On without starting and listen for the fuel pump; then start the car with the hood up and learn what normal sounds like."
  - "Build a Faraday container from a galvanized can or nested foil-wrapped boxes, test it with a phone and a radio, and pack your spare radio and a labeled list."
  - "Calculate your real highway mpg over two tanks, then enter it in the Fuel tab on the Tools page with your tank size and the distance to your out-of-town meeting place."
sources:
  - name: "Report of the Commission to Assess the Threat to the United States from Electromagnetic Pulse (EMP) Attack: Critical National Infrastructures (2008)"
    license: Public domain (US government)
  - name: "NOAA Space Weather Prediction Center: Geomagnetic Storms"
    url: https://www.swpc.noaa.gov/phenomena/geomagnetic-storms
    license: Public domain (US government)
  - name: "FuelEconomy.gov: Driving More Efficiently"
    url: https://www.fueleconomy.gov/feg/driveHabits.jsp
    license: Public domain (US government)
  - name: "NHTSA: Tires"
    url: https://www.nhtsa.gov/equipment/tires
    license: Public domain (US government)
reviewed: 2026-11-28
---

In chapter 3.6 you learned to keep a vehicle ready and to evacuate. This chapter is for when something breaks and there's no tow truck coming, or when the problem isn't the car at all but the fuel, the roads and the grid around it.

## Think like a mechanic

Mechanics don't guess. They narrow it down.

1. **What changed?** After fueling, after a cold night, after a pothole, after deep water?
2. **What does the dash say?** Red means stop now: oil pressure, temperature, charging, brakes. Amber means soon. A **flashing** check-engine light means slow down and stop soon.
3. **Won't start? Work the chain: crank, fuel, spark, air.** No crank is electrical (terminals, battery, starter). Cranks but won't catch is fuel, spark or air: listen for the fuel pump's two-second hum at key-on, and smell the tailpipe for raw fuel.
4. **Use your senses.** Smoke color, smells, sounds, puddle colors and how the car feels tell you most of what a scan tool would. The tables in [diagnosing car trouble without a scan tool](topic:vehicle-diagnosis) are worth printing for the glove box.

## The big five roadside failures

| Failure | Field fix | Key danger |
| --- | --- | --- |
| Flat tire | Spare, or plug a tread puncture and reinflate | Working on the traffic side; jacking on soft ground |
| Dead battery | Clean terminals, jump pack | Hydrogen gas; frozen or cracked batteries |
| Overheating | Heater on full, pull over, cool, top up, tape small hose leaks | **Never open a hot radiator cap** |
| Broken belt | Replace with a spare; drive in short hops only if the water pump isn't on that belt | Overheating in minutes |
| Blown fuse | Same-amp spare; swap relays with a nonessential circuit to test | A higher-amp fuse can start a fire |

Details and kit list: [roadside repairs that get you moving](topic:roadside-repairs).

## EMP and solar storms: separate the myth from the plan

**A solar storm** threatens the grid, not your car. Your vehicle runs fine; the gas pumps, traffic lights and cell towers might not.

**A high-altitude EMP** adds a fast pulse (E1) that can damage small electronics. Government testing of 1986 to 2002 vehicles found that engines off were unharmed, a few running vehicles stalled and most restarted, and many had minor glitches. The bigger effect would be crashes and blocked roads from vehicles stalling at once, and the grid going down for a long time.

So the household plan, in order:

1. **Fuel** in the tank (above half) and in rotated cans.
2. **Paper maps** and a planned route home.
3. **A shielded box of spares**: radio, jump pack, code reader, and, for an older backup vehicle, its engine computer, ignition module and relays, labeled.
4. **A no-fuel backup**, like a bicycle.

Spending thousands on a 1970s truck is optional. A vehicle you maintain well, with fuel and spares, is the realistic goal. See [EMP, solar storms and your vehicle](topic:emp-and-vehicles).

## Faraday containers

A closed metal container, lined inside, with a lid that makes metal contact all the way around. A galvanized trash can, an ammo can with the gasket bridged, or nested foil-wrapped boxes all work. **Test it**: a phone inside shouldn't ring, and a radio inside shouldn't play. Store spares, not daily-use gear, and tape the contents list to the lid. See [protecting electronics with a Faraday container](topic:faraday-protection).

## Fuel when the pumps stop

- **Never siphon by mouth.** Use a hand transfer pump or shaker siphon, outdoors, can on the ground.
- Modern cars resist siphoning on purpose; equipment and older vehicles are easier sources of your own fuel.
- **Range = gallons × real mpg**, reduced 15 to 30 percent for load, winter and detours, minus a reserve of at least 50 miles.
- Slowing to 55 mph and driving gently can add 15 percent or more.
- Generators are fuel hogs. Run them on a schedule.
- Fuel is precious in a long outage. Log it, ration it, and don't advertise it.

The Fuel tab on the [Tools page](__ROOT__tools/#fuel) runs these numbers for your own vehicle. Details: [moving fuel and stretching your range](topic:fuel-transfer-range).
