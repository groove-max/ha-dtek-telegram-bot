# Changelog

All notable changes to this project will be documented in this file.

## Unreleased

- Automatic schedule images highlight added outage time in pale red and cancelled time in pale green, including partial hours. The bot compares confirmed intervals for the same profile, recipient, group and date. Highlights survive time marker updates and restarts. The first image, missing data and forecasts never trigger a change highlight.

## [0.5.0-rc9] - 2026-11-10

**Regular GitHub release**, without the Pre-release flag. Requires Home Assistant 2026.3.0+. Status automation actions require **DTEK Monitor 2.0.0-rc8 + DTEK Telegram Bot 0.5.0-rc9**. Existing features retain their earlier compatibility.

- Accept authenticated Home Assistant actions to refresh the existing pinned status or send a new status using the selected profile’s templates and configured recipients. Sending works with automatic status disabled. Requires the matching DTEK Monitor update.
- Add bounded requests, cooldowns, persistent duplicate suppression, per-bot worker routing and explicit delivery acknowledgements. Preserve private recipients, test routing, status message ownership and existing notification settings.
- Document native HA automation setup and conditional battery templates in English and Ukrainian. Battery thresholds remain standard HA automations; no rules or new notifications are enabled automatically.


**Upgrade:** update Monitor through HACS and restart HA, then update the bot through the HA app store and restart the app. Existing profiles, recipients, templates and status IDs are preserved. No new automation or notification is enabled automatically. Allow up to 30 seconds for profiles to appear in the native HA action selector.

**Validation:** 640 bot tests and 832 integration tests passed locally, including the new actions on HA 2026.3.0. An isolated cross-component check verified rendered sensor values, editing the same status message and duplicate suppression after a process restart.

[Automation setup and battery example](DOCS.md#ha-status-actions) · [Автоматизації та приклад батареї](DOCS.uk.md#ha-status-actions)

## [0.5.0-rc8] - 2026-11-10

**Regular GitHub release**, without the Pre-release flag. Requires Home Assistant 2026.3.0+ on amd64/aarch64. These template features do not require a new DTEK Monitor version.

- Add per-profile message templates with shared/default inheritance, immediate saving and independent editor drafts. All recipients of one personal profile share its template; existing overrides retain their behavior.
- Insert any HA sensor or binary sensor into notifications and reusable statuses using Jinja state/attribute helpers. Add searchable sensor suggestions, keyboard navigation and live preview. Missing telemetry does not become zero or trigger repeat outage notifications; public greetings cannot read home sensors.

- Document the complete battery example in English and Ukrainian, including which templates to edit for power loss/restoration, schedule changes and every status variant. Clarify unavailable values, profile inheritance, test destinations and rollback.

**Upgrade:** update the bot through the HA app store and reload its web editor. Existing templates stay shared, and recipients, sensor bindings and notification settings are retained. No new battery text or notifications are enabled automatically. Profile-template saves take effect without restarting; configuration changes still require **Apply**.

**Validation:** 620 unit tests and 67 browser scenarios, plus a live apartment-HA check with a battery sensor and a private Telegram test. Release CI checks both supported image architectures.

[Battery setup](DOCS.md#battery-template-example) · [Приклад заряду батареї](DOCS.uk.md#battery-template-example) · [Upgrade guide](docs/UPGRADING.md) · [Оновлення](docs/UPGRADING.uk.md)

## [0.5.0-rc7] - 2026-11-09

**Regular GitHub release**, without the Pre-release flag. Requires Home Assistant 2026.3.0+ on amd64/aarch64. Regional announcements require **DTEK Monitor 2.0.0-rc7**.

- Show regional DTEK announcements in building and personal statuses, schedule/group notifications and schedule images, with a link to the official source. Keep published schedules accessible and distinguish retrieval errors from emergency warnings.
- Add **3. Сповіщення → 📢 Оголошення ДТЕК** for each profile. Enable or disable notices, choose status/message/image placement and control forecast pauses independently. Existing profiles default to enabled; background refresh preserves drafts and disabled sub-options.
- Pause upcoming-outage warnings and timetable-derived restoration estimates only when the integration reports a fresh, unambiguous emergency declaration matching the address and date. Recheck before sending; do not replay a cached restoration prediction after a Telegram failure. Physical power and voltage monitoring remain independent.
- Refresh tracked schedule images when announcement conditions change, without treating each successful recheck timestamp as new image content.
- Fix status edits, sends and incoming updates containing Telegram link-preview options. Omitted aiogram defaults no longer cause a local error after a successful Telegram response.
- Fix literal HTML links in plain-text status, schedule and group notifications, including private status replies. Keep source URLs clickable and preserve custom template text; HTML captions retain their own formatting.

**Upgrade:** update **Monitor to 2.0.0-rc7**, restart HA, then update **Bot to 0.5.0-rc7** through the HA app store and reload its editor. Existing recipients, sensor bindings, templates, pinned messages and delivery history are retained. Review the new announcement switches per profile. Older integrations keep their previous behavior without announcement support; they can be retained for existing compatible features. No readings are sent by the update.

[Building announcements](docs/BUILDING.md#dtek-announcements-next-to-the-schedule) · [Особисті сповіщення](docs/PERSONAL.uk.md) · [Upgrade guide](docs/UPGRADING.md) · [Оновлення](docs/UPGRADING.uk.md)

## [0.5.0-rc6] - 2026-11-06

**Regular GitHub release**, without the Pre-release flag. Requires Home Assistant 2026.3.0+ on amd64/aarch64.

### Telegram menus and easier setup

- Use Telegram’s native command menu alongside the existing buttons for schedules, readings, history, documents and help. Preserve reading/photo drafts during navigation and require confirmation before submission or an account change.
- Add explicit `/connect` requests, revocable personal invitation links and Telegram’s native recipient picker. Users, groups and channels can be added to a draft without copying numeric IDs; the HA owner still applies access. Keep unsaved editor choices during background refresh.
- Optionally let verified building group/channel members request status and schedules privately. Check membership and bot permissions on every interaction; access never includes cabinet readings or private notifications. This feature is off by default.

### Clearer, quieter schedules

- Show the full day on one wide row, with exact outage ranges below the table, a current-time line and dimmed elapsed time. Keep readable pages for large group lists, consistent menu icons and one **All groups** action with optional hidden address/highlights.
- Attach all-groups schedule images to schedule/group changes by default. Today/tomorrow pictures and albums are always silent; the main text keeps its configured sound. Images use verified data and delivery tracking without repeating the text after a media failure.
- Optionally refresh the latest automatic image for today in place, every 5 minutes by default (configurable 1–60 minutes). Real table changes refresh it immediately. Keep tracking across restarts, promote tomorrow’s picture at midnight and respect Telegram backoff; unavailable data never creates replacement posts.
- Do not announce a change solely because yesterday expires at midnight. Preserve genuine changes, newly published dates, cancellations and retries after a failed send.
- Send a revised end of an ongoing hourly outage immediately after the schedule text, silently and labelled as a schedule estimate. Suppress the later identical operator estimate; emergency/repair forecasts remain separate.
- Use DD.MM.YYYY and DD.MM.YYYY HH:MM consistently. Resolve building schedules even when HA entity names have been translated or renamed.

### Reliable power and voltage notices

- Prevent repeated sensor updates from cancelling a voltage warning during delivery. Send normalization only after a confirmed warning, with persistent incident tracking and fresh-data validation; low-to-high jumps never count as normal.
- Make normalization silent by default with its own **Напруга в нормі** checkbox under **Додаткові параметри → Тихий режим повідомлень**. Keep low/high warning sound independent. Omit unnecessary phase labels for a single sensor.
- Show power-period duration only when observation is complete. Omit it after telemetry gaps or restarts; retain internal checkpoints without counting disconnected time as a known outage.

**Upgrade:** use **DTEK Monitor 2.0.0-rc6** with **Bot 0.5.0-rc6**; update the integration first, restart HA, then update the app and reload its editor. Existing recipients, sensors, templates, pinned messages and delivery history are preserved. Schedule-image attachments and silent voltage normalization default to on; periodic image refresh and private access for building members remain opt-in. No readings are submitted automatically. One Telegram token must have only one incoming-update collector.

[Upgrade guide](docs/UPGRADING.md) · [Оновлення](docs/UPGRADING.uk.md) · [Private menus and setup](docs/PERSONAL.md) · [Особистий режим](docs/PERSONAL.uk.md)

## [0.5.0-rc5] - 2026-10-26

**Regular GitHub release**, without the Pre-release flag. Requires Home Assistant 2026.3.0+.

- Keep the confirmed Apply progress visible while HA ingress temporarily returns gateway errors during the app restart. Preserve newer drafts, reject stale poll errors and confirm success only after the new process loads matching settings; do not retry saves automatically or hide failed activation.

- Render exact minute boundaries on an hourly scale in paginated schedules and the full PNG. Consume the integration’s precise timeline segments, preserve DST and unknown coverage, and retain compatibility with older half-hour grids.

- Revalidate power evidence immediately before Telegram delivery so a notification cannot use an observation superseded while saving state. Apply new-report recovery confirmation to single voltage sensors as well as paired sources. Explain same-supply sensor selection in the editor and English/Ukrainian guides, without adding configuration fields.
- Prevent false power recovery from a single positive polling cycle or a voltage reading that conflicts with the independent grid sensor. Require new periodic reports after the recovery delay. Do not treat a normal reporting pause as sensor disappearance or age a fresh contradiction into an outage. Preserve rapid confirmation from explicit loss/unavailability; calculate measurement freshness across clock changes in UTC.
- Support several authorized Telegram users in one personal account profile. Keep independent delivery state, pinned statuses, menus, reminders, document delivery and reading confirmations. Preserve existing single-user routes; recipient discovery appends users without replacing editor drafts.
- Open schedules with personal/building groups; browse all groups in readable 12-row pages with morning/afternoon scales, explicit unknown assignments and a separate full PNG download. Navigation replaces the previous menu screen and never changes a dated request into another day silently.

- Display Kyiv source group IDs (for example, `GPV29.1`) instead of local variant numbers in statuses, schedule alerts, previews and old/new group changes. Keep notification identities, selected groups and private cabinet verification unchanged. Saved templates retain group headings through the compatibility context; website label visibility remains available separately.

**Upgrade:** update Monitor to **2.0.0-rc5** first for exact-minute grids, restart HA, then install **Bot 0.5.0-rc5** and reload its editor. Existing single-user profiles, sensor bindings, templates and pinned messages are retained. Add family members in the profile’s **Telegram** step and apply the settings; discovery alone never grants access. Each new recipient must first send `/start`. No readings are submitted automatically.

**Power timing:** after a confirmed outage, periodic sensors must report presence again at or after the restore delay. This can add a normal reporting interval to recovery notifications. Event-driven binary sensors do not need repeated reports. See the [power guide](docs/POWER.md) / [налаштування датчиків](docs/POWER.uk.md).

[Upgrade guide](docs/UPGRADING.md) · [Оновлення](docs/UPGRADING.uk.md) · [Family access and schedules](docs/PERSONAL.md) · [Особистий режим](docs/PERSONAL.uk.md)

## [0.5.0-rc4] - 2026-10-23

**Regular GitHub release**, without the Pre-release flag. Install through the Home Assistant app store. Requires HA 2026.3.0+; private photos and documents require **DTEK Monitor 2.0.0-rc4**.

- Attach optional per-tariff meter photos in a private reading review. Choose a tariff, send a photo or image file, check the optimized preview and explicitly confirm through HA. Replacing a photo invalidates old confirmation buttons; expired or cancelled drafts cannot submit. Image bytes are not stored in the delivery journal.
- Open **DTEK documents** in the private menu and optionally receive new PDFs automatically. The 30-minute check starts with a silent baseline and preserves delivery deduplication across restarts. Protected downloads are limited to the assigned account; unsupported files direct the user to the official cabinet. Real inspection-act availability and download remain unverified; this feature is experimental.
- Fix **Apply** saving settings without restarting the app: use Supervisor's permitted self-restart endpoint, show restart failures and report success only after a new process loads the saved settings. Preserve drafts and activation progress across page reloads.
- Update English/Ukrainian setup, compatibility, photo and document instructions. Cover photos, account permissions, document delivery and delayed restarts with backend and browser tests.

**Upgrade:** update Monitor to **2.0.0-rc4**, restart HA, then update the app and reload its editor. Send `/start` for the current private menu. Tokens, recipients, templates, sensor bindings, pinned statuses and delivery history are preserved. Document notifications are initially off. No readings are submitted automatically.

**Verified:** a real single-zone Odesa photo submission was accepted and confirmed in DTEK history. Live multi-zone photo submission and the resulting inspection act still need validation.

[Private mode](docs/PERSONAL.md) · [Особистий режим](docs/PERSONAL.uk.md) · [Upgrade guide](docs/UPGRADING.md) · [Оновлення](docs/UPGRADING.uk.md)

## [0.5.0-rc3] - 2026-10-21

**Regular GitHub release**, without the Pre-release flag. Install through the Home Assistant app store. Requires HA 2026.3.0+.

- Explain DTEK API incompatibility separately from an expired login in private menus, with links to the latest integration release and support. Do not ask users to re-enter a working password for a meter-service failure.
- Pair with **DTEK Monitor 2.0.0-rc3** to restore meter data after the authorization-format change and keep available account data usable during partial DTEK outages. Update the integration first.
- Clarify partial service failures and confirmed cabinet-group selection in the English/Ukrainian private-mode guides. Add regression coverage for the new error response.

**Upgrade:** update the integration and restart HA, then update the bot. Existing tokens, recipients, templates, sensor bindings, pinned statuses and delivery history are preserved. No meter readings are submitted automatically.

[Upgrade guide](docs/UPGRADING.md) · [Оновлення](docs/UPGRADING.uk.md)

## [0.5.0-rc2] - 2026-10-20

**Published as a regular GitHub release**, without the Pre-release flag. Install through the Home Assistant app store; the bot is an app, not a HACS integration. Requires HA 2026.3.0+, amd64/aarch64.

Version 0.5 adds private cabinet profiles alongside building alerts, private menus and history, confirmed readings, reminders, detected Telegram recipients, configurable power sources and a simpler settings wizard. Building alerts remain compatible with Monitor 1.7.0/2.0.0b1; use **Monitor 2.0.0-rc2** for the complete private workflow.

**Upgrade:** back up app data and HA configuration, update the integration first, then the app. Existing bot tokens, chats, templates, sensor bindings, status pins and delivery history are preserved. No readings are sent automatically.

- Offer a separate calibration correction during manual reading review, using the integration's captured per-tariff sensor samples and reference store. Require explicit confirmation that physical readings were taken at the displayed sample times; saving never submits to DTEK. Requires Monitor 2.0.0-rc2.
- Show modern DTEK Day/Night tariff codes as readable names in private reading entry, confirmations, history and reminders without changing the values or codes passed to the integration.
- Document regional personal profiles with the Monitor 2.0.0-rc2: Kyiv oblast and Dnipropetrovsk oblast cabinets and group lookup are experimental. The integration also supplies verified Kyiv private groups when public labels are hidden; building-mode labels remain independent.
- Treat explicitly unverified cabinet groups as a temporary notification pause instead of repeated worker errors. Preserve acknowledged schedules and resume checks when verified groups return; never substitute building groups.

[Upgrade guide](docs/UPGRADING.md) · [Оновлення](docs/UPGRADING.uk.md)

[Private mode](docs/PERSONAL.md) · [Особистий режим](docs/PERSONAL.uk.md)

## [0.5.0-rc1] - 2026-10-20

**Release candidate — for testing before the final 0.5.0 release.** Requires Home Assistant OS, HA 2026.3.0+, and amd64/aarch64. Personal mode and PNG menus require **DTEK Monitor 2.0.0-rc1**; existing building notifications also work with Monitor 1.7.0 and 2.0.0b1.

### Start here

- Use **address schedules** for a building group, channel or private chat. Use **personal cabinet** for an explicitly assigned private user's account, readings and reminders. Both can share a bot token.
- A four-step editor guides source → Telegram → notifications → review. Choose recipients detected after `/start`, or enter their numeric IDs. Drafts survive background updates.
- Update the integration first for personal mode, then the bot. Existing recipients, sensor bindings, templates and delivery history are preserved; no personal profile or submission permission is enabled automatically.
- The app store reads the repository version and may offer this RC even though GitHub marks it as a prerelease. Keep automatic app updates off if you want to stay on 0.4.1.

[English: upgrade and rollback](docs/UPGRADING.md) · [Українська: оновлення та відкат](docs/UPGRADING.uk.md)

[English user guide](README.md) · [Український посібник](README.uk.md)

### Changes since 0.4.1

- Complete the profile setup flow for new and existing profiles, with inline bot onboarding, explicit recipient selection, detailed review, and draft-safe live summaries.


- Add a four-step profile wizard, compact profile cards with one editor at a time, a single Apply action and optional tools. Preserve drafts across profile navigation, refresh and page reload; keep explicit private-owner authorization.
- Separate grid-presence sources from voltage display/quality alerts. Support binary polarity, voltage and frequency, one or two independent same-line sources, per-source freshness and optional live MQTT verification. A declared mains-powered secondary can corroborate an explicit grid loss after a grace period; missing, conflicting or restored data stays unknown. Preserve existing modes, timings and multiphase configurations without automatic migration.
- Test source combinations, contradictory/invalid/stale reports, disappearing devices, reconnects, debounce behavior and wizard draft protection. Document sensor contracts and the new setup in English/Ukrainian.

- Keep one current private menu screen, including schedule images, with persistent tracking and retryable cleanup. Preserve status, alerts and reminders; pin existing status messages without recreating them and omit the status button only when an automatically refreshed pinned status is enabled. Offer an account selector for several personal profiles. Respect Telegram's 48-hour deletion limit.
- Discover private recipients, groups and channels through the existing update collector. Add bot-specific recipient selectors alongside manual IDs, with unavailable-recipient handling, bounded metadata storage and no automatic authorization. Preserve editor drafts on refresh and isolate recipient lists when changing bot tokens. Document setup and Telegram limitations in English/Ukrainian.
- Use the shared status templates for private status requests, including overrides, voltage and schedule freshness. Add icons, clearer schedule buttons, reusable navigation and a menu return that cancels pending reading confirmations; style reading results, reminders and errors consistently. Document independent personal notification switches.
- Preserve Telegram field aliases when handling real incoming commands and callbacks, so private menus respond correctly. Keep incoming payloads out of the journal when feedback capture is disabled; test with real aiogram update models.
- Add `receive_commands` so several HA servers can send through one Telegram token while only the cabinet server receives private commands; expose the switch in the editor and document shared-token setup.

- Add personal profiles alongside existing building profiles, with an explicit private Telegram recipient, separate reading/reminder permissions and current cabinet groups only. Reuse schedule notifications and power detection without falling back to another building group.
- Add private menus for status, today/tomorrow all-group PNG tables, manual or energy-sensor reading proposals, explicit confirmation and read-only result checks. Keep account management and detailed dashboards in HA; reuse the integration's submission and calibration protections.
- Send optional rate-limited private introductions with project links to unconfigured users. Share one update consumer with test feedback; retain cursors, reject stale/replayed commands and preserve an existing webhook.
- Isolate profile state, prevent personal data from being routed to shared test chats, invalidate obsolete confirmations, and announce verified group changes even before publication without claiming an empty schedule.
- Document setup, compatibility, authorization and behavior in English/Ukrainian; add backend, browser and image regression tests. Add Pillow and Cyrillic fonts for deterministic PNG rendering.

**Compatibility:** Personal profiles and PNG menus require DTEK Monitor 2.0.0-rc1. Existing building profiles remain compatible with 1.7.0/2.0.0b1. No personal profile, submission permission or reminder is enabled automatically; private introductions default to on and can be disabled. Save and restart to apply configuration.

- Read history directly from DTEK even when HA has never submitted readings. Hide inactive records by default, retain warning statuses and add show-all/newer/older navigation. Keep submission result checks separate from official monthly settlement.
- Use the integration's calibrated cumulative-energy proposal in the reading form, with observation time and explicit confirmation. Never silently drop unavailable source data or retry an uncertain submission.
- Keep the Status button when an automatically refreshed pinned status is not configured. Allow editing the public welcome template, including its links; account data is never supplied to that template.
- Refresh English/Ukrainian guides for installation, profiles, detected recipients, independent power sources, private permissions, templates and upgrade/rollback.

## [0.4.1] - 2026-10-19

- Compare logical schedule intervals within the displayed days, preserving groups and sources while ignoring midnight splitting, timezone notation and translated titles. Migrate legacy fingerprints without suppressing real changes or acknowledging failed sends.
- Deduplicate advance warnings by group and start time, preserving old acknowledgements and sent/uncertain delivery-journal outcomes across upgrades. End-time revisions update schedules/status rather than repeating countdown warnings.
- Use continuous publication coverage for warning and pinned-status times. Mark an end at an unverified boundary as unknown; validate the status snapshot against group/revision races, fetch midnight continuations and apply the same presentation in previews and custom-template context.
- Cover upgrades, restarts, concurrent checks, failed/ambiguous sends, multiple groups, publication gaps, DST and unknown-end formatting with regression tests; document behavior in English and Ukrainian.
- Require fresh independent grid-loss confirmation for low/zero voltage in `loss_plus_voltage`. Conflicting or unavailable evidence produces an unknown state instead of false outage/recovery messages. Single-sensor detection and existing confirmation delays are preserved.
- Cover transient zero readings, missing/stale witnesses, MQTT replay and delayed/recovering loss signals with regression tests; document paired-sensor rules in English and Ukrainian.

**Upgrade:** Existing settings and Telegram delivery history are preserved; no configuration migration is needed. In paired-sensor mode, a zero voltage reading now also requires fresh confirmation from the independent grid-loss sensor. Updated integration versions provide the coverage metadata needed to mark an unverified schedule end as unknown. Custom warning templates receive `end: "невідомо"` in this case; reset the override to use the new default wording.

## [0.4.0] - 2026-10-19

- Choose a different Telegram bot for each address, or share one bot profile between several addresses. Manage profiles in the new **Telegram bots** tab.
- Keep existing addresses on the default bot and migrate its saved status and delivery history automatically. Bot profiles have independent workers, delivery journals and test destinations.
- Verify tokens with Telegram before saving; keep additional tokens in private app storage and out of configuration exports. Protect concurrent edits, token changes and deletion of profiles that are still in use.
- Send template tests only to the selected bot's explicit test chat. The production chat is never used as a fallback.
- Document multi-bot setup, backups, DTEK Monitor 1.7.0 / 2.0.0b1 compatibility, building/account boundaries, group selection and beta upgrades in English and Ukrainian.
- Add routing, migration, delivery and editor regression tests. Refresh Python setup in CI and align dependency lower bounds with the pinned runtime.

**Upgrade:** Back up the app before updating. Existing addresses continue using the default bot; no new profiles are required. Use **Save and restart** after changing profiles or address assignments. Additional bot tokens are included in app backups, not in exported address YAML.

## [0.3.13] - 2026-10-17

- Preserve configuration and per-template drafts during refresh, validation, previews and delayed saves; reject conflicting saves from another tab.
- Keep selected template addresses stable when the address list changes; support empty configurations, keyboard section controls and narrow screens.
- Add browser regression tests to CI and JSON-safe validation errors to the editor API.

- Start new installations without sample address subscriptions; preserve existing user configuration.
- Share release checks with branch/PR CI and build/test both amd64 and aarch64 images.

- License new releases under PolyForm Noncommercial 1.0.0; earlier MIT releases keep their original terms.

- Rewrite English/Ukrainian guides with personal chat, group and channel setup; clarify destination help and cover all chat types, pin permissions and private test routing with regression tests.

- Separate unknown telemetry from confirmed power loss; retire unavailable-as-off inference while retaining legacy configuration compatibility.
- Use monotonic debounce deadlines, a 5-second freshness watchdog and independent telemetry-loss/recovery notices. Preserve confirmed outage history through unknown periods.
- Validate loss-trigger freshness, reject invalid/future voltage samples, reset loss confirmation after restart and debounce per-phase notifications.
- Reject retained MQTT replay for configured loss witnesses via a passive HA websocket subscription; require live payloads matching the HA sensor.
- Add transition, restart, freshness, MQTT replay and disconnection regression tests; expose telemetry settings in the editor.
- Disable standalone telemetry notices by default while keeping pinned status updates; preserve the line break before the recovery caveat.
- Document one backed-up grid-input voltage sensor as a complete supported setup, with reporting, connectivity and freshness requirements; keep the second loss sensor optional.
- Remove repeated single-group labels from the pinned status; place the next planned interval on its own line and share formatting with template previews.

## [0.3.12] - 2026-10-17

- Respect HA's group-label visibility: display local schedule variants when the operator hides public group numbers, including Kyiv city / KEM.
- Keep opaque IDs for selection, source validation and deduplication; only presentation changes. Existing public/legacy group formatting stays compatible.
- Use the same presentation for schedule/group/upcoming messages, pinned status and template previews. Explain selected-group behavior in the address editor.
- Add hidden-group presentation and provenance regression tests.

## [0.3.11] - 2026-10-17

- Share schedule delivery acknowledgements between group-change and schedule-change notifications; serialize concurrent handlers per address and defer schedule updates while a group notification is pending.
- Persist acknowledgement only after successful delivery; failed sends remain retryable and later schedule changes still notify.
- Remove the unpublished-dates note from group notifications. An incomplete empty calendar produces only the group change, without an all-clear claim.
- Add regression tests for event order, concurrent ticks, failed delivery, restart, disabled group notifications and publication coverage.

## [0.3.10] - 2026-10-17

### Fixed

- Recheck provider and address identity together with groups and snapshot revision before schedule notification delivery.
- Use the integration's explicit coverage contract: unpublished dates cannot trigger an all-clear notification, and group-change messages explain incomplete publication.
- Preserve compatibility with integrations that do not yet expose provider/coverage metadata.

## [0.3.9] - 2026-10-17

### Fixed

- Require the integration's verified schedule flag and stable snapshot identity when fetching schedules and immediately before automatic schedule/group/countdown notifications.
- Revalidate after persistent state writes, so a failed poll or same-group schedule change during a pending send cannot deliver the old text.
- Reject display-only saved calendar events. Recovery refetches current events and does not replay warnings for already started outages.
- Remain compatible with integrations predating the freshness attributes; those still use the existing group/calendar checks.

## [0.3.8] - 2026-10-17

- Avoid repeating a schedule group already identified by the message header; retain labels for ambiguous or multi-group schedules.
- Isolate test routing, state and message ownership; collect Telegram feedback and delivery evidence in SQLite.
- Reconcile complete address groups after unavailable/reconnect, preserve per-group calendars and support an explicit selected group.
- Reject failed calendar responses instead of announcing an empty schedule.
- Detect stale voltage, preserve voltage alert timers and apply outage debounce during periodic reconciliation.
- Revalidate calendar notifications before retrying; deduplicate upcoming alerts across countdown changes and expire them at outage start.
- Keep voltage retry streams independent per sensor and ignore stale/restored recovery samples.
- Pin tested Python dependencies for Docker and CI; run tests with real runtime imports.
- Persist bounded retries for explicit temporary Telegram failures and retain ambiguous results for inspection.
- Save state/config atomically, use the actual Home Assistant config mount, and show saved/active configuration differences.

## [0.3.7] - 2026-04-22

### Fixed

- Suppressed duplicate emergency snapshot notifications when Home Assistant delivers the same outage-start snapshot more than once.

## [0.3.6] - 2026-04-22

### Fixed

- Suppressed voltage quality alerts for missing phases so zero or phase-loss values no longer generate false low-voltage notifications.
- Cleared active voltage quality alerts silently when a phase drops below the presence threshold, avoiding misleading recovery chatter during real phase loss.

## [0.3.5] - 2026-04-16

### Fixed

- Added configurable voltage hysteresis so low/high voltage alerts normalize only after returning to a safer range instead of flapping at the threshold.
- Exposed the voltage hysteresis control in the ingress UI and persisted it in runtime config.

## [0.3.4] - 2026-04-15

### Fixed

- Fixed ingress editor reloads after save so the web UI now reflects the latest persisted runtime config instead of stale startup state.
- Preserved saved voltage quality thresholds and other runtime fields in the web UI after save and refresh.

## [0.3.3] - 2026-04-13

### Fixed

- Preserved unsaved ingress UI drafts during editing and paused background refresh while configuration or templates are being changed.
- Resolved DTEK schedule group detection against both legacy `schedule_group` entities and current `primary_schedule_group` entities so Telegram status messages show the active group correctly.

## [0.3.2] - 2026-04-13

### Added

- Added Home Assistant add-on branding assets with dedicated `logo.png` and `icon.png` files.

### Fixed

- Updated `actions/setup-python` to `v6` to remove deprecated Node 20 runtime warnings in GitHub Actions.
- Preserved the original uploaded artwork under `.assets/logo-source.png` while generating Home Assistant-compatible asset sizes.

## [0.3.1] - 2026-04-13

### Fixed

- Adjusted add-on metadata to satisfy current Home Assistant add-on linter rules.
- Removed deprecated architectures from public repository metadata and build config.
- Fixed YAML formatting issues that broke `yamllint` in GitHub Actions.
- Pinned the default Docker base image argument to satisfy `hadolint`.

## [0.3.0] - 2026-04-13

### Added

- Public repository metadata for Home Assistant custom add-on distribution, including `repository.yaml`, add-on translations, and end-user documentation.
- GitHub Actions workflows for add-on validation, unit tests, Docker smoke build, and tag-based GitHub releases.
- Full ingress UI import/export for single addresses and for the whole runtime configuration draft.
- Detailed English and Ukrainian documentation focused on installation, configuration, operating modes, and real-world usage.

### Changed

- Prepared the project for publishing as a standalone GitHub add-on repository instead of a local-only development add-on.
- Clarified that the add-on is designed to work together with `ha-dtek-monitor`, using DTEK data and local Home Assistant sensors as separate signal sources.

### Fixed

- Separated browser download/export flows from on-device config save flows in the ingress editor so export no longer implies writing to the add-on filesystem.
