# Steam terms note

Date checked: 2026-12-26
Prepared by: Claude (AI assistant) from the sources below. Reviewed by Chin on: (fill in date)
Not legal advice. Items marked UNCLEAR are judgment calls or things not confirmed.

## Sources read
- Steam Web API Terms of Use (full text): https://steamcommunity.com/dev/apiterms (last updated July 2010)
- Steam Web API documentation page: https://steamcommunity.com/dev (an old-looking page; some copies mention only Team Fortress 2 item APIs)
- Steam Subscriber Agreement (full text): https://store.steampowered.com/agreement (last updated 2026-09-10)
- Steamworks Web API docs: https://partner.steamgames.com/doc/webapi_overview (only partly read, via search excerpts)

## Findings

| # | Question | Finding (own words) | Where | Confidence |
|---|---|---|---|---|
| 1 | Daily call limit | 100,000 calls per day. | API ToU s2 | Read in full |
| 2 | What does the licence cover? | Access the Web API, use it in my declared "Application", and show Steam Data to end users for their personal use via that Application. A public portfolio dashboard fits the spirit but is not explicitly confirmed. | API ToU s1-2 | UNCLEAR for public display |
| 3 | Is an API key needed? | The docs page says all use of the Web API requires a key, and the key is personal, confidential and not shareable. My test of GetNumberOfCurrentPlayers worked WITHOUT a key, so docs and behaviour disagree. Decision: register a key and send it on calls (see to-do). | Docs page; API ToU s2 | Conflict found |
| 4 | Commercial use | The Subscriber Agreement licenses Steam content and services for personal, non-commercial use. This project is a non-commercial portfolio project. Do not monetise it or sell the data. | SSA s2.A, s2.G | Read in full |
| 5 | Automation clause | SSA s4.C bans scripts and bots that interact with Steam "Content and Services" in any manner (examples: account creation, faking gameplay stats, earning rewards, scripted reviews). The Web API is a separate licensed service whose ToU explicitly allows programmatic access, so documented API calls appear permitted. Scripted scraping of store or community pages, or use of undocumented endpoints, is riskier. Decision: documented Web API endpoints only. This is my interpretation, not a ruling. | SSA s4.C; API ToU s2 | Interpretation |
| 6 | Polling behaviour | Must not degrade Steam. Use polite polling, retries with waiting, and never bypass limits. | API ToU s2 | Read in full |
| 7 | Branding / attribution | The ToU licenses Valve name, logo and links for pages using the data, "per the documentation". The docs' "Valve Brand and Links" section only covers OpenID sign-in buttons, so I found no other attribution rule. Decision: put a plain credit line and a link to Steam on any public page, no logos, and no nofollow on the link. | API ToU s3; docs page | Partly confirmed |
| 8 | Affiliation | Must not look endorsed by or affiliated with Valve. May say I used the Steam Web API. | API ToU s2, s5 | Read in full |
| 9 | User data | The privacy-policy and user-consent rules concern data about Steam users. This project collects game-level data only (player counts, news posts). Never collect individual profiles, friend lists or inventories. | API ToU s2 | Read in full |
| 10 | Marketing | No unsolicited marketing use. | API ToU s2 | Read in full |
| 11 | Deleting data | On ending use, delete all copies of Steam Data. No retention limit is stated while in use. | API ToU s11 | Read in full |
| 12 | Stability | Valve can change, suspend or end the API or my access at any time without notice. Terms can change, and continued use counts as acceptance. | API ToU s1, s10, s11 | Read in full |
| 13 | Unofficial endpoints | Store details and market endpoints are not in Valve's documented Web API, can change, and third-party notes say they are tightly limited. Combined with row 5: not used. | Third-party notes; SSA s4.C | Decision |
| 14 | Reselling | A third-party summary claimed a reselling ban. I did not find it in the API ToU text. Not planning to sell data anyway. | API ToU (all sections) | Checked |
| 15 | Document age | API ToU dates from 2010, and the docs page looks older than the current API. Expect gaps. Verify endpoints against current Steamworks docs. | Page footers | Known gap |

## Decisions for this project
1. Use only documented Web API endpoints: GetNumberOfCurrentPlayers and GetNewsForApp.
2. Non-commercial, portfolio only. No selling data.
3. Poll politely (target 15-minute interval), retries with backoff, honour HTTP 429.
4. Public pages carry: "Data from the Steam Web API. Not affiliated with or endorsed by Valve." plus a link to Steam.
5. Game-level data only. No Steam user data.

## UNCLEAR / to-do
- [ ] Register a Steam Web API key and confirm sign-up requirements (account type, "domain name" field). Not verified.
- [ ] Confirm whether the keyless call still works over time. Do not rely on it.
- [ ] Judgment call: does an aggregated public dashboard count as "personal use via my Application"? Keep public output aggregated, with the credit line.
- [ ] Read the newer Steamworks Web API docs fully for these two endpoints (rate limits, caching, response fields).

Re-check this note monthly. Terms can change without notice.