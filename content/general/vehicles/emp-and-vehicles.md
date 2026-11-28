---
title: EMP, solar storms and your vehicle
slug: emp-and-vehicles
area: vehicles
state: general
summary: Government testing suggests most cars would keep running after an EMP, but some would stall and the grid, fuel pumps and traffic signals would not. Plan for no fuel and jammed roads first, and protect a few spare parts.
tags: [EMP, electromagnetic pulse, solar storm, geomagnetic storm, vehicle, older vehicle, diesel, electric vehicle, hardening, spare parts, Faraday]
level: advanced
sources:
  - name: "Report of the Commission to Assess the Threat to the United States from Electromagnetic Pulse (EMP) Attack: Critical National Infrastructures (2008)"
    license: Public domain (US government)
  - name: "NOAA Space Weather Prediction Center: Geomagnetic Storms"
    url: https://www.swpc.noaa.gov/phenomena/geomagnetic-storms
    license: Public domain (US government)
  - name: "NOAA Space Weather Scales"
    url: https://www.swpc.noaa.gov/noaa-scales-explanation
    license: Public domain (US government)
reviewed: 2026-11-28
---

"An EMP kills every car on the road" is a staple of novels and online forums. The public evidence is more mixed and, for vehicles, more reassuring. The things around the car (fuel, roads, signals, phones, the grid) are a much bigger problem than the car itself.

For the wider picture of what fails and for how long, see the scenarios [EMP attack](topic:ia/scenario-emp) and [severe solar storm](topic:ia/scenario-solar-storm).

## Two different threats

**A high-altitude EMP** comes from a nuclear weapon detonated far above the atmosphere. It arrives in three parts:

- **E1**: an extremely fast pulse, over in billionths of a second. This is the part that can damage small electronics, including the computers and sensors in vehicles, by inducing voltage spikes in wires that act like antennas.
- **E2**: similar to nearby lightning. Equipment with lightning protection mostly handles it, unless E1 already damaged that protection.
- **E3**: a slow pulse lasting seconds to minutes. It pushes current through very long conductors like power lines and pipelines, and can overheat and destroy large grid transformers.

**A severe solar (geomagnetic) storm** produces something like E3 only. It threatens the power grid, long-distance communications, GPS accuracy and satellites. **It does not damage cars, phones or other small electronics directly.** After a solar storm, your car still runs; the gas station pumps may not.

## What testing showed

The congressional EMP Commission tested 37 cars, model years 1986 to 2002, and 18 trucks in an EMP simulator, raising the field strength until something happened or the simulator reached its limit. Broadly:

- With the **engine off**, no vehicle was damaged.
- With the **engine running**, a few vehicles stalled. Most restarted right away. Many more had nuisance problems such as flickering dashboards.
- The Commission estimated that a real EMP could stall a modest share of vehicles on the road at that moment, perhaps around one in ten, and that the resulting crashes and pile-ups would block traffic, especially in cities.

Important limits: testing stopped at the first sign of trouble or at the simulator's maximum, so stronger fields could cause more damage. The vehicles tested are now old; newer ones have far more electronics, though modern vehicles also undergo more electromagnetic compatibility testing. Nobody can promise how a specific vehicle will fare.

## Which vehicles hold up best

| Vehicle type | EMP | Grid down for weeks |
| --- | --- | --- |
| Pre-1980s carbureted gas engine with points ignition | Very little electronics to damage | Runs as long as there is fuel; parts are getting scarce |
| Older mechanical-injection diesel (no electronic engine control) | Very little to damage | Diesel stores longer than gas; can run on farm diesel |
| 1980s and 1990s with simple engine computer | Some risk; spare computer and ignition parts are cheap | Good, easy to repair |
| Modern gas or diesel vehicle | Likely to survive per testing, but not guaranteed | Fine until fuel runs out |
| Electric or plug-in hybrid | Unknown; heavily electronic | Only as good as your ability to charge: home solar with batteries, or a generator |
| Bicycle, especially with a trailer | Unaffected | Excellent for 10 to 40 miles a day with no fuel at all |

You don't need a 1970s pickup to be prepared. For most households the practical answer is: keep the vehicle you have in good shape, keep fuel in it, and have a no-fuel backup such as a bicycle.

## Hardening what you have

Spend effort in this order:

1. **Fuel.** Keep the tank above half, and store a rotated supply. See [fuel storage](topic:fuel-storage) and [moving fuel and stretching your range](topic:fuel-transfer-range).
2. **Paper.** Paper road maps of Iowa and your county, and your route home, in the car. See [map reading](topic:map-reading).
3. **Spare parts in a shielded container.** For an older vehicle, a spare engine computer (ECU), ignition module, fuel pump relay and the sensors most likely to fail are relatively cheap. Put them in a sealed metal container (see [protecting electronics with a Faraday container](topic:faraday-protection)) with a label saying which vehicle they fit, and keep the factory service manual with them.
4. **Small electronics in the same container**: a handheld radio, a small jump pack, a cheap code reader, a headlamp, spare batteries.
5. **A no-fuel backup**: a bicycle with good tires, a patch kit and a pump.

Things that help less than people think:

- **Disconnecting the battery** does little against E1, because the vehicle's own wiring is the antenna. It's still sensible for a vehicle in long storage.
- **Parking in a metal building** offers some shielding but has gaps at doors and windows. It's a bonus, not a plan.
- **Expensive "EMP shields"** that plug into a vehicle have little independent public test data. Spend the money on fuel and spare parts first.

## If it happens while you're driving

1. Expect cars around you to slow or stop suddenly, and traffic signals to go dark. Slow down and leave space.
2. If your engine dies, coast to the shoulder. Power steering and brake assist may go with it; steer and brake harder than usual.
3. Try restarting after the car is stopped. In testing, most stalled vehicles restarted.
4. If it won't restart, check fuses before anything else (see [roadside repairs](topic:roadside-repairs)), then swap in any shielded spare parts.
5. Assume phones, radio stations and the grid may all be down, and plan your way home with paper maps.

:::note
Precision farm equipment depends on GPS. During the May 2024 geomagnetic storm, the strongest in two decades, many Midwest farmers lost GPS auto-steer accuracy in the middle of planting. Any farm operation should know how to run its equipment without GPS guidance.
:::
