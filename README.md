<!-- Profile README for github.com/Jason-Omondi -->

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f172a,100:0e7490&height=190&section=header&text=Jason%20Omondi&fontColor=ffffff&fontSize=46&fontAlignY=36&desc=Software%20by%20day%20%C2%B7%20Hardware%20by%20night%20%C2%B7%20Nairobi&descAlignY=58&descSize=17&animation=fadeIn" alt="Jason Omondi: software by day, hardware by night" />
</p>

<p align="center">
  <a href="https://github.com/Jason-Omondi">
    <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=19&duration=3200&pause=900&color=22D3EE&center=true&vCenter=true&width=680&lines=Backend+%26+mobile+engineer+%E2%80%94+Go+%C2%B7+.NET+%C2%B7+Flutter;By+night%3A+KiCad+boards%2C+firmware+and+3D-printed+cases;10%2C000+GPS+pings%2Fs+%C2%B7+0+lost+across+crash+drills;From+the+PCB+to+the+pipeline+to+the+phone" alt="Typing summary" />
  </a>
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/jason-omondi-00a06019b/"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
  <a href="https://dev.to/jasonomondi"><img src="https://img.shields.io/badge/dev.to-0A0A0A?style=for-the-badge&logo=devdotto&logoColor=white" alt="dev.to" /></a>
  <a href="mailto:jason.naboth@gmail.com"><img src="https://img.shields.io/badge/Email-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" /></a>
  <!-- X handles cannot contain "-": put your real handle here, then uncomment.
  <a href="https://x.com/YOUR_HANDLE"><img src="https://img.shields.io/badge/X-000000?style=for-the-badge&logo=x&logoColor=white" alt="X" /></a>
  -->
  <img src="https://komarev.com/ghpvc/?username=Jason-Omondi&label=profile%20views&color=0e7490&style=for-the-badge" alt="Profile views" />
</p>

---

## 👋 About me

I build systems end to end, and I like being able to prove they work.

- 🌞 **By day:** software engineer for backend systems, APIs and mobile apps. Flutter apps and ASP.NET Core middleware connected to Microsoft Dynamics 365 Business Central, M-Pesa and bulk SMS.
- 🌙 **By night:** hardware. PCBs generated from Python in KiCad, firmware in C, enclosures in build123d, and 3D viewers so you can see the device before it exists.
- 📏 **How I work:** every claim gets a number, and every number gets a script that reproduces it. Decisions are recorded as ADRs.
- 🔭 **Now building:** **fleet-stream**, a vehicle-tracking system covering the device, the streaming pipeline and the driver/dispatcher app.
- 💬 **Ask me about:** event streaming and idempotency, Go, ASP.NET Core, Flutter, ERP integrations, KiCad.

---

## 🛰️ Flagship: fleet-stream, from PCB to pipeline to phone

One system built across three repos. A GPS tracker I designed sends pings into a Go streaming pipeline, which feeds a live map and a Flutter app.

```mermaid
flowchart LR
    T["📟 fleet-tracker<br/>BG95-M3 · eSIM · 4-layer PCB"] -->|"LTE-M, batched,<br/>same event_id on retry"| I["ingest · Go"]
    P["📱 fleet-stream-mobile<br/>Flutter driver app"] -->|pings| I
    I --> R[("Redpanda<br/>12 partitions")]
    R --> C["consumer · Go<br/>one DB transaction per batch"]
    C --> DB[("TimescaleDB<br/>history · trips · alerts")]
    C --> RD[("Redis<br/>last positions")]
    RD --> M["mapapi · WebSocket"]
    M --> L["🗺️ live map"]
    M -->|live fleet| P
```

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/Jason-Omondi/fleet-stream"><b>⚡ fleet-stream</b></a> · Go · Redpanda · TimescaleDB · Redis<br/>
      <sub>Real-time fleet tracking for 1,000 vehicles around Nairobi, running on one laptop with Docker Compose.</sub><br/><br/>
      <img src="https://github.com/Jason-Omondi/fleet-stream/raw/HEAD/docs/img/live-map.gif" alt="fleet-stream live map" width="100%" />
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/Jason-Omondi/fleet-tracker"><b>📟 fleet-tracker</b></a> · KiCad · build123d · Python<br/>
      <sub>An LTE-M/GNSS tracker: a 62 × 46 mm PCB, a printable case and a virtual device that runs the firmware logic.</sub><br/><br/>
      <img src="https://github.com/Jason-Omondi/fleet-tracker/raw/HEAD/media/assembly.gif" alt="fleet-tracker case opening up" width="100%" />
    </td>
  </tr>
</table>

**Measured, not claimed** ([full results and scripts](https://github.com/Jason-Omondi/fleet-stream/blob/main/docs/results.md)):

| | Result |
|---|---|
| Sustained throughput | **10,000 pings/s for 10 minutes**: 5.98 M accepted, 0 rejected |
| Map freshness at 10k/s | **p95 0.99 s** (target < 2 s) |
| Geofence alert latency at 10k/s | **p95 0.97 s** (target < 5 s) |
| Crash testing | 4 × 500k pings, 10–12 hard kills each: **0 missing, 0 duplicate rows** |
| Failure drills (Postgres, Redis, Redpanda, consumers…) | **8 of 8 passed**, poison record dead-lettered |

---

## 🔧 Night shift: hardware

<table>
  <tr>
    <td width="45%" valign="top">
      <img src="https://github.com/Jason-Omondi/pcb-badge/raw/HEAD/media/badge_blink.gif" alt="PCB badge blinking Morse code" width="100%" />
    </td>
    <td valign="top">
      <a href="https://github.com/Jason-Omondi/pcb-badge"><b>🪪 PCB Badge</b></a><br/>
      A credit-card-sized PCB business card:
      <ul>
        <li><b>NFC</b> (NXP NT3H2111): tap it with a phone to open this profile, no battery needed</li>
        <li><b>ATtiny85</b> blinks <code>JASON-OMONDI</code> in Morse code, then sleeps at under 1 µA</li>
        <li>PCB-coil antenna tuned to about 13.7 MHz, with an ENIG gold finish on black solder mask</li>
        <li>Schematic and layout <b>generated from Python</b>, ERC and DRC clean</li>
      </ul>
      <b>fleet-tracker</b> board: Quectel BG95-M3 (LTE-M / NB-IoT + GNSS), soldered MFF2 eSIM, USB-C charging. Routed by a grid router I wrote.
    </td>
  </tr>
</table>

---

## 🧰 Toolbox

| | |
|---|---|
| **Languages** | <img src="https://skillicons.dev/icons?i=go,cs,dart,kotlin,py,c,js&perline=7" alt="Go, C#, Dart, Kotlin, Python, C, JavaScript" /> |
| **Backend & mobile** | <img src="https://skillicons.dev/icons?i=dotnet,flutter,androidstudio,nodejs,html,css&perline=6" alt=".NET, Flutter, Android, Node.js, HTML, CSS" /> |
| **Data & streaming** | <img src="https://skillicons.dev/icons?i=kafka,postgres,redis,mysql&perline=4" alt="Kafka/Redpanda, PostgreSQL, Redis, MySQL" /> ![SQL Server](https://img.shields.io/badge/SQL_Server-CC2927?style=flat-square&logo=microsoftsqlserver&logoColor=white) ![Dynamics 365 BC](https://img.shields.io/badge/Dynamics_365_BC-0B53CE?style=flat-square&logo=dynamics365&logoColor=white) |
| **Ops & observability** | <img src="https://skillicons.dev/icons?i=docker,prometheus,grafana,linux,git,githubactions&perline=6" alt="Docker, Prometheus, Grafana, Linux, Git, GitHub Actions" /> |
| **Hardware** | ![KiCad](https://img.shields.io/badge/KiCad-314CB0?style=flat-square&logo=kicad&logoColor=white) ![build123d](https://img.shields.io/badge/build123d-CAD-3776AB?style=flat-square&logo=python&logoColor=white) ![AVR](https://img.shields.io/badge/ATtiny85-AVR_C-E70012?style=flat-square&logo=microchip&logoColor=white) ![LTE-M](https://img.shields.io/badge/LTE--M%20%2F%20GNSS-BG95--M3-555?style=flat-square) ![NFC](https://img.shields.io/badge/NFC-NT3H2111-555?style=flat-square) ![three.js](https://img.shields.io/badge/three.js-viewers-000?style=flat-square&logo=threedotjs&logoColor=white) |

---

## 💼 Experience

<details open>
<summary><b>Full-stack engineer · Kobby Technologies</b> · Nairobi</summary>

- **Fleet management for KEPHIS:** Flutter app with GPS tracking, a .NET Web API middleware layer, and sync into Dynamics 365 Business Central. Reporting in Power BI.
- **M-Pesa and bulk SMS middleware for LBDA:** REST connectors for payments and notifications, with transaction status tracking and audit trails.
- **Finance and location tracking for Ed Partners Africa:** sales, invoicing and approvals moved from the ERP into a mobile app, saving the client extra ERP licences.
- **Employee self-service:** leave, payroll and HR data in Flutter, backed by ASP.NET Core with LDAP-based RBAC.
</details>

<details>
<summary><b>Data engineering intern · Safaricom PLC</b> · 2023</summary>

- ETL with Apache NiFi, Informatica and Spark across 8 transactional sources, with **99.8 % pipeline uptime**.
- Revenue-reporting pipelines and a BI migration from Informatica to Amazon Athena and S3.
</details>

---

## 📊 GitHub activity

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://github-readme-stats.vercel.app/api?username=Jason-Omondi&show_icons=true&include_all_commits=true&count_private=true&hide_border=true&theme=tokyonight" />
    <img height="165" src="https://github-readme-stats.vercel.app/api?username=Jason-Omondi&show_icons=true&include_all_commits=true&count_private=true&hide_border=true" alt="GitHub stats" />
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://github-readme-stats.vercel.app/api/top-langs/?username=Jason-Omondi&layout=compact&langs_count=8&hide_border=true&theme=tokyonight" />
    <img height="165" src="https://github-readme-stats.vercel.app/api/top-langs/?username=Jason-Omondi&layout=compact&langs_count=8&hide_border=true" alt="Top languages" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://streak-stats.demolab.com?user=Jason-Omondi&hide_border=true&theme=tokyonight" />
    <img src="https://streak-stats.demolab.com?user=Jason-Omondi&hide_border=true" alt="Contribution streak" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Jason-Omondi/Jason-Omondi/output/github-snake-dark.svg" />
    <img src="https://raw.githubusercontent.com/Jason-Omondi/Jason-Omondi/output/github-snake.svg" alt="Contribution snake" />
  </picture>
</p>

---

<p align="center">
  <code>.--- .- ... --- -. -....- --- -- --- -. -.. ..</code><br/>
  <sub>That's my handle in Morse code, the same pattern the PCB badge blinks.</sub>
</p>

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0e7490,100:0f172a&height=110&section=footer" width="100%" alt="" />
