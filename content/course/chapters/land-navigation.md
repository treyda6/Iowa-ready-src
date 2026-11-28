---
title: Land navigation without GPS
slug: land-navigation
level: 2
minutes: 45
summary: Maps, compass bearings, section roads and natural direction finding.
objectives:
  - Read a topographic or county road map, including scale, contour lines and symbols.
  - Take and follow a compass bearing, and orient a map.
  - Use Iowa's section-line grid to measure distance and find your position.
  - Estimate distance by pace count and time.
  - Find direction without a compass from the sun, stars and landscape.
  - Use handrails, catching features and aiming off to avoid getting lost.
read:
  - map-reading
  - compass-basics
  - direction-without-compass
  - ia/section-roads-iowa
quiz:
  - q: "On a map with a scale of 1:24,000, one inch on the map equals:"
    choices: ["24,000 inches, or 2,000 feet on the ground", "24,000 miles", "1 mile", "24 feet"]
    answer: 0
    why: "1:24,000 is the scale of USGS 7.5-minute topo maps. One inch is 2,000 feet, so about 2.6 inches make a mile."
  - q: "Contour lines that are very close together mean:"
    choices: ["Steep ground", "Flat ground", "A river", "A road"]
    answer: 0
    why: "Each contour line marks one elevation. Close lines mean elevation changes fast over a short distance: a steep slope or bluff. In Iowa, look for these along the Loess Hills and river bluffs."
  - q: "What is 'orienting' a map?"
    choices: ["Turning the map so its north matches real north, so features on the map line up with the land", "Folding it neatly", "Marking your route on it", "Finding the legend"]
    answer: 0
    why: "Once the map is oriented, a road going left on the map goes left in front of you. Use a compass or line it up with a known road or landmark."
  - q: "You count about 62 paces (each time your left foot lands) per 100 meters on flat ground. Over rough brush, you should expect:"
    choices: ["More paces per 100 meters", "Fewer paces per 100 meters", "Exactly the same", "Half as many"]
    answer: 0
    why: "Shorter steps on rough ground, uphill, in snow or carrying a load mean more paces for the same distance. Adjust your count, and track distance with beads or knots."
  - q: "In much of rural Iowa, gravel roads cross about every:"
    choices: ["1 mile", "10 miles", "100 yards", "5 miles"]
    answer: 0
    why: "The Public Land Survey grid divides Iowa into 1-mile-square sections, and many roads follow section lines. Count intersections to measure miles. The grid breaks near rivers, bluffs and correction lines."
  - q: "What is 'aiming off'?"
    choices: ["Deliberately aiming to one side of a target on a long linear feature, so you know which way to turn when you reach it", "Missing your target", "Shooting a compass bearing", "Following the sun"]
    answer: 0
    why: "If you aim straight at a bridge on a creek and miss, you don't know whether to go left or right. Aim deliberately to the left, and when you hit the creek you know the bridge is to your right."
  - q: "At midday in Iowa, where is the sun in the sky?"
    choices: ["Roughly due south", "Due north", "Directly overhead all year", "Due east"]
    answer: 0
    why: "In the Northern Hemisphere, the sun is in the southern part of the sky at solar noon (which is around 1 PM during daylight saving time in Iowa). It rises in the east and sets in the west, more to the southeast and southwest in winter."
  - q: "How do you find Polaris, the North Star?"
    choices: ["Follow the two stars at the end of the Big Dipper's cup upward about five times their distance apart", "It's the brightest star in the sky", "It's always on the horizon", "Look straight overhead"]
    answer: 0
    why: "The 'pointer stars' of the Big Dipper lead to Polaris. It's not especially bright. It sits about 41 to 43 degrees above the northern horizon in Iowa, matching your latitude."
  - q: "What is a 'handrail' in navigation?"
    choices: ["A long feature like a road, river, fence or power line you can follow toward your goal", "A railing on a bridge", "A rope", "A compass part"]
    answer: 0
    why: "Handrails make navigation easier and safer. In Iowa, fences, tree lines, creeks, railroads and section roads are everywhere."
scenarios:
  - title: Walking out of the Loess Hills
    setup: |
      You're hiking in Loess Hills State Forest in Harrison County. Your phone died. You know your car is at a trailhead on a gravel road that runs roughly north-south about 1.5 miles west of you. You have a paper map of the area, a baseplate compass and 2 hours of daylight left. The hills are steep with brushy ravines between grassy ridges.
    ask: |
      Explain how you'll navigate back to the car, step by step, including how you'll handle the terrain and how you'll know if you've overshot or missed the trailhead.
    model: |
      1. **Stop and orient:** spread the map, use the compass to orient it to north. Identify where you think you are from visible ridges and ravines and contour shapes.
      2. **Plan with features, not just a straight line:** the gravel road is a perfect **catching feature**: walk west and you can't miss it, since it runs north-south across your path.
      3. **Aim off:** decide whether the trailhead is likely north or south of where you'll hit the road. Then aim deliberately to one side (say, a bearing slightly south of the trailhead) so that when you hit the road you know to turn north.
      4. **Use terrain:** in the Loess Hills, walking along ridge tops is far easier than crossing steep brushy ravines. Follow a ridge heading generally west (a handrail), even if it isn't a perfectly straight line, and check your compass often.
      5. **Track distance:** use your pace count (adjusted for hills) or time (about 2 miles per hour in rough terrain at best). After 1.5 miles of westward progress, you should be near the road.
      6. **Backstop:** if you've gone more than about 2 miles west without hitting the road, stop; you've probably veered. Re-check the map for the next road or feature.
      7. **On the road:** turn the planned direction (north, if you aimed south) and walk to the trailhead.
      8. **Daylight:** with 2 hours, you have time, but if it's getting dark before you reach the road, stop in a sheltered spot, since walking ravines in the dark is how people get hurt.
    points:
      - Orients the map with the compass first
      - Uses the gravel road as a catching feature
      - Aims off deliberately so they know which way to turn at the road
      - Uses ridges as handrails rather than fighting through ravines
      - Tracks distance by pace count or time
      - Sets a backstop distance to recognize overshooting or drifting
      - Considers daylight and stopping before dark
  - title: Lost without a compass
    setup: |
      Your car slid off a county road in a snow squall in Kossuth County. Once the squall clears, you see you're on a gravel road in flat, open farmland with no landmarks except a distant farm grove and a grain elevator on the horizon. Your phone is dead. It's 2 PM on a clear day. You remember passing the town of Algona (with that elevator) to your south before turning onto gravel roads.
    ask: |
      How do you figure out where you are and which way to go, without a compass?
    model: |
      1. **Direction from the sun:** at 2 PM (standard time in winter), the sun is a bit west of due south, low in the sky. Face it; south is slightly to your left; north is behind you.
      2. **Direction from the road grid:** gravel roads here almost certainly run true north-south or east-west. Combined with the sun, you know which way your road runs.
      3. **Distance from the grid:** each crossroads is about a mile apart. If you remember roughly how many intersections you passed after leaving the highway, you can estimate where you are.
      4. **Landmarks:** the grain elevator in the direction of the sun's side (south) is likely Algona. That is a large, visible landmark to navigate toward.
      5. **Decide whether to walk:** if the car is safe and visible, someone may come along; staying is often best in winter. If conditions are good, daylight is long enough, and the farm grove is close (less than a mile, visible), walking to the farmhouse for help is reasonable. Tell yourself the turn-back time.
      6. **Mark your route:** note each turn so you can find the car again.
    points:
      - Uses the sun's position to find south
      - Uses the section-road grid to confirm cardinal directions
      - Uses intersections to estimate distance
      - Identifies the elevator as a landmark for town
      - Weighs staying with the car against walking a short, visible distance
      - Sets a turnaround time or marks the route
drills:
  - "Measure your pace count: walk 100 meters (a football field plus about 10 yards) and count every time your left foot lands. Do it three times and average."
  - "Orient a map of your county using a compass, then without one, using roads and the sun."
  - "On a clear night, find the Big Dipper and use it to find Polaris. Note which landmark sits under it from your yard."
  - "Do a short orienteering course. Many Iowa county conservation boards and state parks have permanent courses."
sources:
  - name: "USGS: Finding your way with map and compass"
    url: https://www.usgs.gov/educational-resources/finding-your-way-map-and-compass
    license: Public domain (US government)
  - name: "USGS: How to get your map and compass to face the same direction"
    url: https://www.usgs.gov/educational-resources/how-get-your-map-and-compass-face-same-direction
    license: Public domain (US government)
  - name: "NOAA NCEI: Magnetic declination calculator"
    url: https://www.ngdc.noaa.gov/geomag/declination.shtml
    license: Public domain (US government)
  - name: "BLM General Land Office Records: Rectangular Survey System"
    url: https://glorecords.blm.gov/s/article/Rectangular-Survey-System
    license: Public domain (US government)
  - name: "NASA: What is the North Star and how do you find it?"
    url: https://science.nasa.gov/solar-system/what-is-the-north-star-and-how-do-you-find-it/
    license: Public domain (US government)
reviewed: 2026-11-28
---

Phones die, GPS signals drop in deep ravines and storms, and cell towers go dark in disasters. A paper map and a $15 compass never run out of battery. Iowa is one of the easiest states to navigate in, thanks to its section-road grid, but its river bluffs, Loess Hills and big public lands still get people lost.

## Reading a map

- **Scale:** USGS topo maps are 1:24,000 (1 inch = 2,000 feet). County road maps are smaller scale and better for driving.
- **Legend:** symbols for roads, buildings, water, wooded areas, power lines and rail.
- **Contour lines:** each line is a constant elevation. Close together means steep. V-shapes pointing uphill mark valleys and streams; pointing downhill, ridges.
- **North:** maps are drawn with true north at the top.

Download or print maps **before** you need them. This app's offline map covers Iowa roads and key facilities.

## Compass basics

1. **Taking a bearing to a landmark:** point the direction-of-travel arrow at it, turn the dial until the orienting arrow lines up under the red needle ("red in the shed"), and read the bearing at the index line.
2. **Following a bearing:** set the bearing, hold the compass flat in front of you, turn your body until the needle sits in the shed, and walk toward a landmark along the direction-of-travel arrow. Repeat landmark to landmark.
3. **Declination:** in Iowa it's only a few degrees, so for short trips you can ignore it. For long, precise legs, check the NOAA calculator.

## Measuring distance

- **Pace count:** count each time one foot lands. Most adults take 60 to 70 paces per 100 meters on flat ground. Count more on hills, brush, snow or with a heavy pack.
- **Time:** walking on roads is about 3 miles per hour; cross-country in rough ground, 1 to 2.
- **Section roads:** in much of Iowa, one intersection to the next is one mile.

## Strategies that keep you found

- **Handrails:** follow a long, obvious feature like a fence line, creek, tree line, railroad or power line.
- **Catching features:** a feature across your path that stops you from going too far (a highway, river or road).
- **Aiming off:** aim to one side of a point target on a linear feature, so you know which way to turn when you hit it.
- **Attack points:** go to an easy-to-find feature near your target, then navigate carefully the last short stretch.
- **Check often:** stop at each landmark, confirm on the map. Being 100 yards off is easy to fix; being 3 miles off isn't.

## Natural direction finding

- **Sun:** rises east, sets west, due south at solar noon (around 1 PM during daylight saving time).
- **Shadow stick:** put a stick upright, mark the shadow tip, wait 15 minutes, mark again. A line from the first mark to the second runs roughly west to east.
- **Polaris:** follow the Big Dipper's pointer stars. It sits over true north, about 41 to 43 degrees up in Iowa.
- **The grid itself:** Iowa's gravel roads almost always run north-south or east-west.

Tree moss and similar folk methods are unreliable. Trust the sun, the stars and the road grid.

## If you're lost

Use STOP. Stay put if someone knows your plan and you're in a safe spot, especially near dark or in bad weather. If you must move, head for the nearest catching feature (in rural Iowa, any road), mark your path, and travel in daylight.
