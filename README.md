<picture>
  <source media="(max-width: 600px)" srcset="./assets/hero-small.svg">
  <img src="./assets/hero.svg" width="100%" alt="Swapnil Mukherjee. Backend and security, mostly in Python. Pixel-art scene: a green goblin in a purple hoodie types at a desk at midnight, with a neon city outside the window.">
</picture>

I'm Swapnil, a computer science student who keeps wondering what happens after an API request leaves the browser. So far that has led to a proxy that catches people touching files they shouldn't, a tracer that follows crypto from wallet to wallet, and a browser extension that gets upset about your tabs.

I work mostly in Python and FastAPI. I learn a system best by building a small one and then finding out how it breaks.

**[Projects](#things-ive-built)** &nbsp;/&nbsp; **[LinkedIn](https://www.linkedin.com/in/swapnil-mukherjee-b63838360)** &nbsp;/&nbsp; **[LeetCode](https://leetcode.com/u/GodspeedSwapnil/)**

<picture>
  <source media="(max-width: 600px)" srcset="./assets/terminal-small.svg">
  <img src="./assets/terminal.svg" width="100%" alt="Terminal session. whoami: swapnil, CS undergrad at IILM University, B.Tech 2025 to 2029. Interests: APIs, distributed systems, security, blockchain forensics, ML. A curl to a backup .env file returns 200 OK, but the file is bait.">
</picture>

## Things I've built

<a href="https://github.com/GodspeedSwapnil/aegis-deception-soc"><picture>
  <source media="(max-width: 600px)" srcset="./assets/projects/aegis-small.svg">
  <img src="./assets/projects/aegis.svg" width="100%" alt="Aegis diagram: normal requests pass through a proxy to the real app, while a request that touches a decoy is diverted into a tarpit.">
</picture></a>

**[Aegis](https://github.com/GodspeedSwapnil/aegis-deception-soc)** is an intrusion detection and containment system. I led backend and AI integration on a team of four. Its FastAPI reverse proxy watches for four kinds of decoys: fake API keys, admin endpoints, account records and backup files. Real users have no reason to touch them, so one touch is a strong signal. Flagged sessions go to a tarpit that serves slow, believable nonsense, while a Random Forest classifies their behaviour and an Isolation Forest scores how unusual it is.

`Python` `FastAPI` `Redis` `scikit-learn`

<a href="https://github.com/NIRMAAN108/NIRMAAN"><picture>
  <source media="(max-width: 600px)" srcset="./assets/projects/nirmaan-small.svg">
  <img src="./assets/projects/nirmaan.svg" width="100%" alt="NIRMAAN diagram: a path lights up from wallet to wallet until it reaches an exchange. When the first data source fails, a backup takes over.">
</picture></a>

**[NIRMAAN](https://github.com/NIRMAAN108/NIRMAAN)** is a blockchain forensics engine that traces transactions across TRON, Ethereum, BNB Smart Chain and Bitcoin. Heuristics flag addresses that probably belong to an exchange, which is where a trail becomes useful to an investigator. When a data provider goes down, the crawlers fail over to another one and the trace keeps going.

`Python` `FastAPI` `Blockchain APIs`

<a href="https://github.com/GodspeedSwapnil/Finpath"><picture>
  <source media="(max-width: 600px)" srcset="./assets/projects/finpath-small.svg">
  <img src="./assets/projects/finpath.svg" width="100%" alt="FinPath diagram: a PDF is scanned, then identity proof, income proof and bank statement are ticked off a checklist.">
</picture></a>

**[FinPath](https://github.com/GodspeedSwapnil/Finpath)** is a simulated loan application that helps people work out which documents they still need. Upload a PDF and it pulls out the text. If it can't, it tells you whether the file is locked, scanned, damaged or empty, and what to do next. "Invalid file" helps nobody.

`React` `JavaScript` `FastAPI` `Python`

<a href="https://github.com/GodspeedSwapnil/tab-goblin"><picture>
  <source media="(max-width: 600px)" srcset="./assets/projects/tab-goblin-small.svg">
  <img src="./assets/projects/tab-goblin.svg" width="100%" alt="Tab Goblin animation: as browser tabs pile up, the goblin goes from happy to bored, annoyed, furious and finally tearful.">
</picture></a>

**[Tab Goblin](https://github.com/GodspeedSwapnil/tab-goblin)** is a Chrome extension with a goblin whose mood depends on how many tabs you have open. Underneath is a Manifest V3 service worker that counts tabs in the background and keeps the popup in sync. It solves no real problem, and it is the reason there's a goblin on this page.

`JavaScript` `HTML` `CSS` `Chrome Extension APIs`

**Also:** [Student Management API](https://github.com/GodspeedSwapnil/student-management-api), a small CRUD service where I worked through FastAPI, Pydantic, SQLAlchemy models and a MySQL connection.

<img src="./assets/divider.svg" width="100%" alt="">

## Toolbox

<picture>
  <source media="(max-width: 600px)" srcset="./assets/toolbox-small.svg">
  <img src="./assets/toolbox.svg" width="100%" alt="Game-style inventory. Equipped: Python, FastAPI, PostgreSQL, Redis, Docker and Git. The rest of the bag is listed below.">
</picture>

**Languages:** Python, Java, C++, JavaScript, SQL<br>
**Backend:** FastAPI, REST APIs, WebSockets, SQLAlchemy, Pydantic, Alembic, Uvicorn<br>
**Data:** PostgreSQL, MySQL, SQLite, Redis, scikit-learn<br>
**Frontend:** React, HTML, CSS, Vite, Chrome Extension APIs<br>
**Everyday tools:** Git, GitHub, Docker Compose, VS Code

## Activity

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="./assets/generated/contributions-light-small.svg">
  <source media="(max-width: 600px)" srcset="./assets/generated/contributions-dark-small.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/generated/contributions-light.svg">
  <img src="./assets/generated/contributions-dark.svg" width="100%" alt="My GitHub contribution calendar. Active days are crystals, and the goblin walks through the year collecting them.">
</picture>

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="./assets/generated/stats-light-small.svg">
  <source media="(max-width: 600px)" srcset="./assets/generated/stats-dark-small.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/generated/stats-light.svg">
  <img src="./assets/generated/stats-dark.svg" width="100%" alt="Dashboard of public GitHub activity: contributions, active days, streaks, public repositories, languages and latest project pushes.">
</picture>

## A word from the goblin

<picture>
  <source media="(max-width: 600px)" srcset="./assets/goblin-says-small.svg">
  <img src="./assets/goblin-says.svg" width="100%" alt="The goblin says: I was hired to count browser tabs. Then I got a desk, a night shift and a proxy. Nobody has mentioned overtime.">
</picture>

The goblin skipped Build with Bharat 5.0, held at Microsoft in Gurugram. I took part, wrote backend logic, wired the components together, and helped test and present our team's prototype.

## Say hello

If you're building something in backend or security, need a hackathon teammate, or found a bug in one of these, I'd like to hear about it.

<a href="https://www.linkedin.com/in/swapnil-mukherjee-b63838360"><img src="./assets/buttons/linkedin.svg" width="31%" alt="LinkedIn"></a>
<a href="https://leetcode.com/u/GodspeedSwapnil/"><img src="./assets/buttons/leetcode.svg" width="31%" alt="LeetCode"></a>
<a href="https://github.com/GodspeedSwapnil?tab=repositories"><img src="./assets/buttons/repositories.svg" width="31%" alt="All repositories"></a>

<picture>
  <source media="(max-width: 600px)" srcset="./assets/footer-small.svg">
  <img src="./assets/footer.svg" width="100%" alt="$ exit. The goblin logged off. The servers didn't. The same desk at sunrise, with the goblin asleep on it.">
</picture>
