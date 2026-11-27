---
title: Building a desk air quality monitor for my 3D printer
description: Using a SEN6x ESPHome project as a starting point, adapted the hardware I had, reworked the screen, and remixed the case into a little standby device.
date: 2026-11-27
tags: [esphome, home-assistant, air-quality, 3d-printing]
---

![The finished monitor on my desk, showing GOOD air quality with CO₂ at 510 ppm](/images/blog/sen6x-air-quality-monitor/on-desk.webp)

I wanted a desk monitor next to my Prusa CORE One and upcoming Formlabs Form Studio 1 to track workspace air quality. Formlabs' Alpha resin is low-emission and free of toxic ingredients like ACMO, but no resin is totally fume-free. Upgrading from an IKEA Vindriktning, I wanted actual data—particulates, VOCs, CO₂—instead of basic status lights.

This post covers what I built, what I changed from the project it's based on, and the handful of things that bit me along the way. Everything is on GitHub in [my fork of SEN6X_ESPHOME](https://github.com/civarson/SEN6X_ESPHOME/tree/main/adafruit-supermini).

> [!NOTE] Built with Claude
> I used Claude heavily on this project, and it wouldn't exist without it. Figuring out how to do all of this and then actually doing it would have taken me several months; with Claude it took a weekend, and I learned a lot along the way. I'm still working out how to benefit from AI in my daily life, and this is one place where I've been genuinely blown away by what it can do. I'm always looking for creative ways to solve problems or be more efficient, and LLMs let me do that.

The starting point is [doctormord's SEN6X_ESPHOME](https://github.com/doctormord/SEN6X_ESPHOME), an ESPHome air quality monitor built around a [Sensirion SEN66](https://sensirion.com/products/catalog/SEN66), an ESP32-C3 and a 1.28" round display, with an [enclosure on MakerWorld](https://makerworld.com/models/2422805). The air-quality logic, the theme engine, the polling that avoids sensor resets and the humidity compensation are all his work. If you want one of these and have his exact parts, build his.

I didn't have his exact parts, and I had opinions about the screen. My version lives in its own `adafruit-supermini` folder in the fork, so his original stays untouched and the credit stays obvious.

## The sensor: Sensirion SEN66

The SEN66 is what makes this project worth doing. One module measures:

- **Particulates:** PM1.0, PM2.5, PM4 and PM10
- **Gases:** VOC index, NOx index, and real CO₂ (not an estimate from VOCs)
- **Climate:** temperature and humidity

Two things to know about it:

- **VOC and NOx are indexes, not concentrations.** About 100 means "normal for this room"; higher means worse than usual. That's exactly what you want for "should I run the purifier", but it isn't a lab number.
- **It needs time to settle.** CO₂ is useful within minutes. VOC and NOx take a few hours and are at their best after about a day of being powered on.

It also has a fixed I²C address (0x6B), which matters more than you'd think. More on that below.

## Hardware

| Part | What I used |
| :---- | :---- |
| Sensor | [Sensirion SEN66](https://www.digikey.com/en/products/detail/sensirion-ag/SEN66-SIN-T/25700945) (Digikey) |
| Sensor adapter | [Adafruit SEN6x breakout (6331)](https://www.adafruit.com/product/6331) (Adafruit) |
| Microcontroller | [ESP32-C3 SuperMini](https://www.amazon.com/clp/B0F12JS872) (Amazon) |
| Display | [Adafruit 1.28" round TFT, GC9A01 (6178)](https://www.adafruit.com/product/6178) (Adafruit) |
| Button (optional) | 12 mm tactile switch (I had one sitting around) |
| Wire | 30 AWG, solid or stranded; the smaller the better for fitting in the case |

### Wiring

**Display → SuperMini**

| Display | SuperMini |
| :---- | :---- |
| Vin | 3.3 |
| Gnd | G |
| SCK | 8 |
| MOSI | 10 |
| TFTCS | 5 |
| DC | 4 |
| RST | 3 |
| Lite (backlight) | 2 |

MISO, SDCS and 3Vo stay unconnected.

**SEN6x breakout → SuperMini** (STEMMA QT cable)

| Wire | SuperMini |
| :---- | :---- |
| Red | 5V |
| Black | G |
| Blue (SDA) | 6 |
| Yellow (SCL) | 7 |

![The case opened up: the display's wiring on the lid, with the SEN66, breakout and SuperMini in the base](/images/blog/sen6x-air-quality-monitor/inside-open.webp)

The SEN66 plugs into the breakout with its JST-GH cable. The optional button goes between pin 1 and G.

> [!NOTE] Why the sensor is on 5V
> The bare SEN66 wants 3.15–3.45 V, so doctormord wires it straight to 3.3 V. The Adafruit breakout has its own 3.3 V regulator, which needs a little headroom, so it's fed from 5V instead. Feed the breakout 3.3 V and the sensor can end up just under its minimum. The breakout also adds I²C pull-ups, which is why I kept it even though it takes up space.

## How I got here (the detours)

This didn't start as an ESPHome project. My first plan was a Waveshare ESP32-S3 touchscreen board with PlatformIO and LVGL, mounted to the printer with magnets. Two things changed my mind:

1. **An address clash.** The SEN6x lives at I²C address 0x6B, and so does the IMU on that Waveshare board. Workable with a second I²C bus, but it was the first sign I was fighting the hardware.
2. **ESPHome already did the hard part.** ESPHome has a built-in `sen6x` component, so the sensor is a few lines of YAML instead of driver code, and the device shows up in Home Assistant natively: no MQTT, over-the-air updates for free.

Then there was the parts shuffle. The first microcontroller I (accidentally) ordered was an ESP32-C3 DevKitM-1, which is far too big for the case. The round display I ended up with is Adafruit's, which is a different shape from the generic module the original case was designed around (round with a tab, 2 mounting holes, an SD slot on the back). The upside of Adafruit's board is its **Lite** pin, so backlight dimming works just like the original. The downside is that I was now designing my own case. Which, to be fair, I'd wanted to do anyway.

## The screen

![The bottom line cycling between the clock and print progress](/images/blog/sen6x-air-quality-monitor/bottom-line.gif)

I reworked the layout around how I actually glance at it:

- **Three thick arcs** around the edge, each assigned to a metric (CO₂, PM2.5 and VOC by default), with their names stacked at 12 o'clock.
- **A status word and a big number** in the middle: GOOD, MODERATE, POOR or BAD, based on whichever metric is currently worst.
- **A 3×2 grid** underneath with temperature, humidity, PM2.5, PM10, VOC and NOx, each colored by its own level.
- **A bottom line** with a clock that slides over to print progress and time remaining while the printer is running.
- **Signal bars** for Wi-Fi, and a loading spinner while the sensor warms up.

The color levels come from thresholds that are editable in Home Assistant. The defaults, inherited from the original project:

| Metric | Moderate from | Poor from | Bad from |
| :---- | :---- | :---- | :---- |
| CO₂ (ppm) | 1000 | 1250 | 1500 |
| PM2.5 (µg/m³) | 15 | 25 | 35 |
| VOC index | 150 | 225 | 300 |
| NOx index | 10 | 50 | 100 |

PM1.0, PM4 and PM10 have their own thresholds too, and the overall status is simply the worst level across all of them.

### Printer progress, without talking to the printer

The monitor never talks to the CORE One directly. It reads three sensors that Home Assistant already has from the PrusaLink integration: status, progress and estimated finish time. That makes it printer-agnostic. The entity IDs are substitutions at the top of the config:

```yaml title="aqs-sen6x-c3.yaml"
substitutions:
  printer_status_entity: sensor.prusa_core_one                 # printing / paused / idle ...
  printer_progress_entity: sensor.prusa_core_one_progress      # 0-100 %
  printer_finish_entity: sensor.prusa_core_one_print_finish    # finish time (timestamp)
```

The status check ignores capitalization and also understands Bambu Lab's (`running`, `pause`) and OctoPrint's (`Printing`, `Paused`) wording. No printer at all? The bottom line just shows the clock.

### Color schemes

![All ten color schemes, in dark and light versions](/images/blog/sen6x-air-quality-monitor/color-schemes.webp)

doctormord's theme engine already lets you recolor the screen from Home Assistant without reflashing. I added ten presets, each with a dark and a light version: Catppuccin, Dracula, Nord, Gruvbox, Solarized, Tokyo Night, Atom One, Rosé Pine, GitHub and Everforest. Yes, this was necessary.

### Everything else is a setting

Anything I found myself reflashing to change became a Home Assistant control instead:

- **Screen rotation.** The changelog has the screen rotated by 180° in builds 7, 10 and 14, and back to 0° in builds 8 and 13, as the case and the board's mounting changed. Build 15 made it a setting, which I should have done at build 7.
- **Screen margin**, which pulls the arcs in from the edge so the case's bezel doesn't hide them (about 7 px per millimeter).
- **Sleep hours**, which turn the screen off overnight while readings keep flowing to Home Assistant.
- **Clock** in 12- or 24-hour format, with a blinking colon and its own brightness.
- **Temperature in °F**, with a calibration slider.

The optional button shows the IP address, Wi-Fi strength, uptime and firmware build for 30 seconds on a tap, and restarts the device if you hold it for 3 seconds.

### Sleep faces

![The six sleep face styles](/images/blog/sen6x-air-quality-monitor/sleep-faces.gif)

A dark screen all night looks like a dead device. So during sleep hours, roughly once a minute, a dim sleeping face fades in, breathes for a few seconds and fades back out. There are six styles (Cartoon, Anime, Snore Monster, Moon, Robot and Minimal) plus Random. Brightness, gap length and duration are all adjustable. This is the least necessary feature in the project and possibly my favorite.

## The case

![Inside the case: the SEN66 sensor, with the breakout and SuperMini tucked along the right wall](/images/blog/sen6x-air-quality-monitor/inside-top.webp)

I remixed doctormord's MakerWorld case into what I've been calling the alarm clock:

- **A half-round top** that's concentric with the screen, with the screen and window moved up 11.5 mm to suit.
- **Screw posts for the Adafruit display**, mounted tab-down with M2 × 4 mm self-tapping screws.
- **Rails on the inside wall** that hold the SEN6x breakout.
- **A roomier SuperMini slot.** My wires are soldered to the board's edge pads, and the original slot grips the board by exactly those edges, so the solder joints hit the slot before the board seated. The slots are now wider and deeper, with a squared corner for the joints.
- **A wiring channel** across the top, and side vents carried through the curved wall so air still reaches the sensor.

![Renders of the three front face options](/images/blog/sen6x-air-quality-monitor/case-fronts.webp)

There are three front faces to choose from: an 8-slot clock-radio grille (through-slots, more airflow), a 4-slot version, and an engraved art-deco sunburst. Print one front and the back; the fronts print face-down without supports.

## Developing without flashing

The screen layout lives in one shared file, `common/aqs-ui.yaml`, used by two configs:

- `aqs-sen6x-c3.yaml` is the real device.
- `aqs-preview.yaml` runs the same screen in a 240×240 window on Linux, using ESPHome's `host` platform and SDL, with fake readings that sweep from good to bad over two minutes so every color shows up.

I run the preview under Arch in WSL. Keyboard shortcuts cycle the color schemes, toggle dark and light, and fake the button. Being able to iterate on the layout without reflashing a device made a huge difference in how fast this came together.

```bash frame="terminal"
esphome run aqs-preview.yaml     # opens the preview window
esphome run aqs-sen6x-c3.yaml    # builds and flashes the device over Wi-Fi
```

Every flashed change bumps a build number, which shows up in Home Assistant as the firmware version and on screen after a button tap. Build 21 is current. The full history is in the [changelog](https://github.com/civarson/SEN6X_ESPHOME/blob/main/adafruit-supermini/CHANGELOG.md).

## What it cost

I wanted this to be a cheap build, and it isn't. The sensor alone costs more than a lot of off-the-shelf air quality monitors. Rough US prices at the time of writing, before shipping and tax:

| Part | Approx. price |
| :---- | :---- |
| Sensirion SEN66 | ~$60 |
| Adafruit SEN6x breakout | ~$4.50 |
| Adafruit 1.28" round TFT | ~$17.50 |
| ESP32-C3 SuperMini | $3–6 each, usually sold in multi-packs |
| JST-GH and STEMMA QT cables, wire, button, filament | a few dollars more |
| **Total** | **roughly $85–90** |

The SEN66 is about two-thirds of that. A few ways to bring it down:

- **Use the SEN65 instead.** Same family and same connector, minus the CO₂ sensor, for well under half the price. The catch is that CO₂ is one of the most useful readings in a closed room.
- **Skip the breakout** and wire the bare sensor to 3.3 V the way doctormord does. That saves about $4.50, at the cost of the regulator and pull-ups.
- **Use a generic GC9A01 round display** instead of Adafruit's. It's cheaper, but it's a different shape, so my case won't fit it (doctormord's will). Adafruit's display is also listed as discontinued at DigiKey, so it may get harder to find anyway.

## Build your own

Everything personal sits at the top of `aqs-sen6x-c3.yaml`: your latitude and longitude (for sunrise and sunset dimming), your time zone, and your printer's entities. Wi-Fi and keys go in a `secrets.yaml` you create yourself. The [README](https://github.com/civarson/SEN6X_ESPHOME/tree/main/adafruit-supermini) walks through all of it, including how to find your printer's entity IDs in Home Assistant.

## Credits and licenses

- **Firmware:** based on [doctormord/SEN6X_ESPHOME](https://github.com/doctormord/SEN6X_ESPHOME), which credits [tuct](https://github.com/tuct) for the original driver. GPL-3.0.
- **Case:** remixed from [doctormord's MakerWorld case](https://makerworld.com/models/2422805). CC BY-NC-SA 4.0, so non-commercial use only, with credit, under the same license.
