# 🌙 MyAstroBoard Org

**Open-source tools that get your astrophotography nights ready - from planning to post-processing.**

---

### ✨ Our projects

#### 🔭 [MyAstroBoard](https://github.com/myastroboard/myastroboard)
The self-hosted dashboard for planning your session: weather, observing conditions, ephemerides, tonight's targets and your personal collection, all in one place.

- 🔭 **Plan My Night** - session timeline, exportable to CSV/PDF
- 📒 **Astrodex** - your personal catalog of captured objects
- 🌤️ **Observing conditions** - real-time forecasts (Open-Meteo)
- 🌕 **Ephemerides** - moon, sun, eclipses, aurora, ISS passes
- 🗂️ **Multiple catalogues** - Messier, Herschel 400, OpenNGC, LBN, LDN…
- 🛠️ **Equipment profiles** - telescopes, cameras, mounts, filters + FOV calculator
- 🌍 **Multilingual** - English, French, Spanish, German…

```bash
docker pull myastroboard/myastroboard:latest
```

Try it! [Read Only Demo](https://demo.myastroboard.org/)

#### ✨ [MyAstroShine](https://github.com/myastroboard/myastroshine)
The image processing companion: a self-hosted editor for enhancement, depth effects and stacking - no account, no cloud upload.

- 🖌️ **Workflow editor** - framing, background corrections, curves, colour, detail
- ⚡ **Auto Astro** - one-click adaptive enhancement + built-in presets
- ⭐ **Star handling** - shrink in place, or remove and screen-blend back
- 🌌 **Depth Shift** - parallax effect with a pickable focal point
- 🧩 **Stacking** - calibration, registration, sigma-clipped combination, drizzle
- 🤖 **Optional ML engines** - StarNet2 / DeepSNR for star removal and denoise
- 🔗 **AstroDex integration** - signed webhook, and fully standalone

```bash
docker pull myastroboard/myastroshine:latest
```

#### 🧩 [MyAstroBoard Card](https://github.com/myastroboard/lovelace-myastroboard-card)
![HA Badge](https://img.shields.io/badge/Home%20Assistant-Lovelace%20card-blue)

A Home Assistant Lovelace card for MyAstroBoard: sky conditions, tonight's plan and your Astrodex activity, right on your dashboard.

- 🌌 **Sky now** - night score, sky period, Moon phase and live weather
- 🌃 **Tonight** - best observing window, top 5 targets, next ISS/CSS pass
- 📊 **Activity** - Astrodex stats, sessions, current Plan My Night target
- 🖱️ **Click-through** - every tile opens the entity's more-info dialog
- 🌍 **Localized** - English, French, Spanish, German, Italian, Portuguese
- ⚡ **Zero YAML** - visual editor with device auto-discovery via MQTT

#### 🏠 [MyAstroBoard for Home Assistant](https://github.com/myastroboard/home-assistant-apps) - *Experimental*
![HA Badge](https://img.shields.io/badge/Home%20Assistant-Apps-blue)

Run MyAstroBoard as a Home Assistant app (formerly add-on): no Docker to set up, one click from the app store.

- 📦 **One-click install** - add the repository, install, open the web UI
- 💾 **Backed up with Home Assistant** - your data is included in HA backups
- 🔄 **Follows every release** - updates offered right in Home Assistant
- 🖥️ **amd64 & aarch64** - Raspberry Pi 4/5, Home Assistant Green/Yellow, any x86 PC

#### 🖥️ [MyAstroDisplay](https://github.com/myastroboard/myastrodisplay) - *In development*
A small desk screen that answers "is tonight worth it?" at a glance: a 240x240 ESP32-S3 display paired with your MyAstroBoard, nothing to configure on the device.

- 🎯 **Now** - observing score in a ring, GO / MAYBE / NO-GO colour, the Sun's phase, a live sky of stars and clouds
- 🕘 **Tonight** - hour-by-hour scores, best window, upcoming events with a countdown
- 🔭 **Plan My Night** - takes the screen while your plan runs, target by target
- 🌠 **Event animations** - ISS passes, transits, eclipses, aurora, meteors, comets...
- 🔌 **No tools to install** - flash and set up from a web page, or through the screen's own Wi-Fi portal
- 🌍 **Localized** - every text comes translated from your MyAstroBoard

---

### 🚀 Get started

- **MyAstroBoard**: [code](https://github.com/myastroboard/myastroboard), [installation](https://github.com/myastroboard/myastroboard/blob/main/docs/1.INSTALLATION.md), [quick start](https://github.com/myastroboard/myastroboard/blob/main/docs/2.QUICKSTART.md), [visual tour](https://github.com/myastroboard/myastroboard/blob/main/docs/VISUAL_TOUR.md)
- **MyAstroShine**: [code](https://github.com/myastroboard/myastroshine), [features](https://github.com/myastroboard/myastroshine/blob/main/docs/FEATURES.md), [deployment](https://github.com/myastroboard/myastroshine/blob/main/docs/DEPLOYMENT.md)
- **MyAstroBoard Card**: [code](https://github.com/myastroboard/lovelace-myastroboard-card), [preview & config](https://github.com/myastroboard/lovelace-myastroboard-card/blob/main/README.md#preview)
- **MyAstroBoard for Home Assistant**: [app repository](https://github.com/myastroboard/home-assistant-apps), [documentation](https://github.com/myastroboard/home-assistant-apps/blob/main/myastroboard/DOCUMENTATION.md)
- **MyAstroDisplay**: [code](https://github.com/myastroboard/myastrodisplay), [hardware](https://github.com/myastroboard/myastrodisplay/blob/main/docs/hardware.md)

---

### 🤝 Contributing

The projects are young and contributions are welcome: code, translations, tests, real-world feedback from under the sky. Check each repo's `CONTRIBUTING.md` and open an issue or a discussion.

---

<sub>🐍 Python · 🟨 JavaScript · ⚙️ C++ · 🐳 Docker · 📜 AGPL-3.0 License · Built under a Bortle 4 sky 🌌</sub>
