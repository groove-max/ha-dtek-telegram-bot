# DTEK Telegram Bot user guide

**English** · [Українська](DOCS.uk.md) · [Installation and overview](README.md)

[DTEK Monitor](#dtek-monitor) · [Telegram](#telegram) · [Addresses and chats](#destinations) · [Configuration](#configuration) · [Power detection](#power) · [Notifications](#notifications) · [Templates](#templates) · [Testing](#testing) · [Updates](#updates)

<a id="dtek-monitor"></a>
## Connect DTEK Monitor

Building mode supports the public entities from DTEK Monitor 1.7.0, 2.0.0b1 and 2.0.0-rc7. HA 2026.3.0+ is required. Address support covers Odesa oblast, Kyiv oblast, Dnipropetrovsk oblast and Kyiv city.

| What you need | Configuration |
| --- | --- |
| Building channel/group or private address alerts | Building mode; select an address from discovery. |
| Building linked to an account in My DTEK | Check the building link in cabinet settings, then select that building in the bot. |
| Personal cabinet groups, readings and reminders | Personal profile; recommended pair: bot 0.5.0-rc9 and Monitor 2.0.0-rc8. [Complete setup guide](docs/PERSONAL.md). |

For a shared chat, leave `selected_group` empty: building mode keeps all address groups. You may manually choose a confirmed group in this mode; a selection in My DTEK does not change it. Personal mode instead uses only the cabinet API groups, without manual substitution or fallback to building groups.

Building discovery uses the common entity ID prefix. Renaming individual IDs may break notifications; change the display name in the editor instead. Personal mode has a separate account selector; DTEK passwords are not stored in the bot.

<a id="monitor-upgrade"></a>
### Update the DTEK Monitor integration

Use the [latest compatible release](https://github.com/groove-max/ha-dtek-monitor/releases/latest) through the normal HACS release channel. Working 1.7.0 installations can continue using the bot. However, 1.7.0 has a [known first-setup issue](https://github.com/groove-max/ha-dtek-monitor/issues/5): when no schedule is published, setup can retry indefinitely without creating the address entities. **2.0.0b1 fixes this case** and loads the address independently of schedule availability.

1. Create a full HA backup that includes integration files, `.storage`, app data, `dtek_telegram_bot.yaml` and template overrides.
2. In HACS, select the current DTEK Monitor release (**2.0.0-rc7 or newer**) and restart HA. No prerelease switch is needed; see the [installation guide](https://github.com/groove-max/ha-dtek-monitor/blob/main/docs/UPGRADING.md).
3. Keep the existing integration entry and bot addresses. Existing entity IDs, destinations, sensor bindings and group selections should remain unchanged.
4. Check that the integration entry is loaded, the bot reconnects to HA, and local sensors report fresh values. A missing published schedule alone is not an upgrade failure.
5. If you change bot settings, use **Apply (Застосувати)**. For an optional delivery test, first choose a [test destination](#testing).

Version 2 migrates the integration's configuration format. **Returning to 1.7.0 requires restoring the pre-upgrade backup**, including configuration and old integration files; reinstalling old code alone is insufficient. See the integration's [rollback instructions](https://github.com/groove-max/ha-dtek-monitor/blob/main/docs/UPGRADING.md#return-to-the-previous-version).

<a id="schedule-availability"></a>
### Understand a missing schedule

In Monitor 2.0, check the building's **DTEK connection** and **Schedule availability** entities separately. A connection can be healthy while no daily schedule is published. Schedule availability describes today's data in Kyiv time for the relevant groups:

| State | Meaning |
| --- | --- |
| `current` | A complete daily schedule is verified and contains planned outage intervals. |
| `empty` | Complete daily data confirms no planned outages for that date and those groups. Emergency outages are still possible. |
| `partial` | Only some groups or parts of the day have verified daily coverage. |
| `forecast` | Only forecast/possible-window coverage is available; it does not confirm an empty daily schedule. |
| `missing` | There is not enough published coverage for the date/groups. |
| `unpublished` | The operator has disabled publication. |
| `unsupported` | The address is marked as served by an unsupported external operator. |
| `error` | A request failed or the response could not be validated. |

The bot also checks the requested notification interval and groups, so today's status does not guarantee coverage for tomorrow. It pauses unverified schedule/upcoming-outage messages and resumes checking automatically. A log entry such as `Schedule has not been verified; notifications paused` can therefore reflect missing publication, not a broken Telegram token. Do not select the **Last known schedule (view only)** calendar as a live notification source.

A verified group assignment change can still be announced without a schedule; it never means “no outages”.

At midnight in Kyiv, yesterday's schedule expires silently. An unchanged schedule for the new day is not sent again. Changes to outage times, cancellations and newly published schedules still trigger notifications.

Power monitoring from fresh local sensors can continue while DTEK schedules are unavailable. The `dtek_only` mode still depends on DTEK address data and does not measure actual electricity.

<a id="telegram"></a>
## Set up Telegram

**Without typing IDs:** use the native Telegram selector for people, a group or a channel on the profile’s **Telegram** step. For an already applied personal profile, create an invitation link for family members. The owner still reviews recipients and applies settings. See [invitations and native selection](docs/PERSONAL.md#connection-requests-and-invitations).

**Private access:** choose **🔗 Request access** (`/connect`) in Telegram’s native Menu, then add the applicant to a personal profile on the **Telegram** step and **Apply**. `/start` opens the menu or greeting and does not request access. Manual IDs and detected recipients remain available. See [commands and requests](docs/PERSONAL.md#use-the-menu).

Create a bot with [@BotFather](https://t.me/BotFather), add it to your destination and keep its token private. Use a separate bot for this app to avoid competing update collectors.

| Destination | Setup |
| --- | --- |
| Private conversation | Open your bot and press **Start** before it can message you. |
| Group/supergroup | Add the bot and allow messages. Grant pinning rights if using a pinned status. |
| Channel | Add the bot as an administrator with posting/editing rights for its messages. |

### Simplest option: messages just for you

Create the bot, enter its token in the app and start it. Send `/start`, then select yourself from detected recipients on the profile’s **Telegram** step. You can leave the app’s default `telegram_chat_id` empty. If needed, enter the numeric ID manually; a private ID is positive and group/channel IDs are usually negative. A personal `@username` cannot replace the numeric ID.

Configure your address in HA and enable the notifications you want. `feedback_enabled` is not needed for normal outgoing messages. Pressing Start lets the bot contact you, but does not automatically register an address/subscription: this is an HA-configured notification bot, not a Telegram-command setup wizard.

If you do not need pinning, turn off `status_message.pin` or the entire `status_message.enabled` feature. `delivery_mode: pinned_edit` with `pin: false` still updates one ordinary message. In a group, this also avoids needing pin permission. [Telegram pinning permissions](https://core.telegram.org/bots/api#pinchatmessage).

Each building profile has one destination; a personal profile can have several authorized private recipients. Automatic subscriptions for arbitrary users and selecting individual forum topics are not currently implemented. If a group upgrades to a supergroup and its ID changes, update the configured ID and restart the app.

<a id="destinations"></a>
### Multiple addresses, chats and bots

One installation can monitor several buildings with one or several Telegram bots. Existing addresses keep the **Default bot**, using the token and chat in the HA app Configuration tab. Every address selects one bot profile; an empty address chat uses that profile’s default chat. Each selected bot needs permission to send to its destination.

For example, this runtime configuration follows all groups for two buildings. The first uses the main chat; the second uses its own group. Replace the fictional entity prefixes through discovery and the example chat ID with your own:

```yaml
addresses:
  - entity_prefix: vulytsia_prykladna_12a
    display_name: Example building A
    selected_group: ""
  - entity_prefix: dtek_krem_0123456789abcdef
    display_name: Example building B
    selected_group: ""
    telegram_chat_id: "-1001234567890"
```

To use another bot:

1. Create it with @BotFather and add it to the intended group/channel, or press **Start** in a personal conversation.
2. On the profile’s **Telegram** step, choose **Connect a bot**, or use the **Telegram bots** tab. Enter a label and token. Its default chat can remain empty if each profile specifies its own recipient.
3. Choose **Verify token and save bot**. The app calls Telegram `getMe` and displays the bot’s `@username`; this check does not send a message or verify chat permissions.
4. In **Settings**, choose that bot for an address. Use **Apply (Застосувати)** to apply both profile and address changes.
5. For an optional delivery check, enter a **Test chat** in the profile and use **Templates → Send test**. The button sends only to that bot’s test chat. A missing or inaccessible test destination never falls back to a working group.

One profile can serve several addresses. Adding the same bot twice is rejected to avoid competing update collectors. A new token for the **same** bot can replace the stored token; a different bot needs a new profile. Leave the token blank while editing to keep it. Profiles in use by saved or running addresses cannot be deleted: first change those addresses, save and restart.

The runtime YAML stores only `telegram_bot_id` (`default` or the ID shown in the exported address), not additional bot tokens. Imports retain this reference: add the corresponding bot on the destination HA or choose another profile before saving. Missing profiles pause their addresses; they never silently switch to the default bot.

Clients, delivery journals and incoming-update collectors are separate for each bot. A Telegram error or rate limit for one bot does not stop the other bot workers. Status message IDs and notification acknowledgements are scoped to bot, chat, test/production mode and address. Switching bot or chat creates a new status; the old message stays in the old chat and can be removed manually. Rotating a token for the same bot preserves its status. The first upgrade imports the existing default bot’s state and journal automatically; keep a private backup before updating.

**One chat per building profile; several people per personal profile.** To send the same building to another chat, use **Clone** in the editor: the copy gets its own stable profile ID, notification settings and delivery history. Two profiles may use the same building prefix; their profile IDs must differ. User-managed subscriptions and forum topics are not supported. Use one add-on installation for several profiles.

**Private menu for building members.** On a building profile’s **Telegram** step, you can let its group/channel members privately request status and schedules. This is off by default and requires the bot to be a chat administrator. It does not grant cabinet access or enable private notification delivery. [Setup and multiple-address selection](docs/PERSONAL.md#private-menu-for-building-members).

### Find the chat ID

The editor offers a recipient list beside ID fields. Enable **Receive commands**, write `/start` to your bot, then press **Refresh** in the editor. Groups and channels appear after the bot receives a new message or membership update. Select the correct bot first; personal profiles list private users only. Manual input remains available, and detection does not authorize access. See [detected recipients](docs/PERSONAL.md#detected-telegram-recipients) for setup and limitations.

If another trusted HA configuration already uses this chat, copy its numeric ID. Otherwise, obtain it directly from Telegram using your own bot:

1. Stop any app polling updates for this bot. Do this **before** enabling this app's feedback collector.
2. Send a new message: `/start` in a private conversation, `/start@YourBotUsername` in a group, or a normal administrator post in a channel.
3. Save the script below as `telegram_chat_id.py` on a computer with Python 3 and run `python3 telegram_chat_id.py`. It prompts for the token without echoing it and prints chat IDs/names. It does not send messages or acknowledge updates.
4. Copy the intended chat's ID, including its minus sign, into `telegram_chat_id`. Close the script before starting the app.

```python
import getpass
import json
import urllib.error
import urllib.request

bot_token = getpass.getpass("Bot token: ")
request = urllib.request.Request(
    "https://api.telegram.org/bot" + bot_token + "/getUpdates",
    data=b"timeout=0",
)
try:
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.load(response)
except urllib.error.URLError:
    raise SystemExit("Request failed. Check token, network and other collectors.") from None
seen = set()
for update in payload.get("result", []):
    message = update.get("message") or update.get("channel_post") or {}
    chat = message.get("chat", {})
    if "id" in chat and chat["id"] not in seen:
        seen.add(chat["id"])
        print(chat["id"], chat.get("title") or chat.get("username") or chat["type"])
if not seen:
    print("No chat found. Send a new message to the bot's destination and retry.")
```

An existing webhook conflicts with `getUpdates`; do not remove another service's webhook just to test this app. Use a dedicated bot. Telegram's [update API](https://core.telegram.org/bots/api#getupdates) and [bot privacy rules](https://core.telegram.org/bots/faq#what-messages-will-my-bot-get) explain which new messages the bot receives. A bot is not a general chat-history reader.

A **profile** combines one building/account, its recipients and notification settings (one chat in building mode; authorized private users in personal mode). A **Telegram bot** is the BotFather token used to deliver those messages; several profiles can share it. A **power sensor** reports volts, hertz or presence. An **energy sensor** reports cumulative kWh and is configured in DTEK Monitor for reading suggestions.

<a id="configuration"></a>
## Where settings live

Settings are divided by purpose:

| Location | Settings |
| --- | --- |
| HA app **Configuration** tab | `telegram_bot_token`, `telegram_chat_id`, optional `test_chat_id`, `feedback_enabled` (default `false`). Restart after changing them. |
| App web editor | Addresses, bot selection, power/voltage rules, notifications and templates. Use **Apply (Застосувати)** for runtime changes. |
| **Telegram bots** tab | Additional bot profiles, default/test chats and optional feedback. **Verify token and save bot** stores the profile; restart applies it to notifications. |

The editor stores runtime settings in `dtek_telegram_bot.yaml` in HA's configuration directory. Inside this app, its path is `/homeassistant/dtek_telegram_bot.yaml`; the same file may appear as `/config/dtek_telegram_bot.yaml` in an HA file editor. `/data/config.yaml` is a fallback; an existing fallback is copied when the preferred file is first available. Do not maintain conflicting copies.

`ha_token` is an optional runtime fallback for HA authentication. Leave it empty in a normal Supervisor installation. The editor’s JSON export omits the fallback HA token and all Telegram tokens, but includes addresses and chat IDs. Raw runtime YAML can contain the HA token. Inspect files before sharing.

### Editing safely

Background refresh updates live data without replacing fields you are editing. **Validate** checks the current draft and shows a snapshot; it does not save it. **Save** writes settings; **Apply (Застосувати)** also applies them to the running app. If you keep typing during a save, those later edits remain unsaved.

Bot tokens stay only in the current form until submission and are never returned by the API or stored in browser draft storage. A background refresh preserves this form; closing/reloading the page discards unsaved profile fields. Profile saves also reject concurrent edits; use **Reload profile** to load the saved values before retrying.

Configuration and individual template drafts survive page reloads in the same browser tab when session storage is available. Closing the tab can remove them; export important configuration drafts before closing it. Template drafts remain separate when you switch templates or addresses. Preview uses the current text without saving it.

If another tab or a file edit changes the saved version, saving reports a conflict instead of overwriting it. Export your configuration draft (or copy the template text), choose **Load saved**, then reconcile your changes. Loading saved data explicitly discards the current draft after confirmation.

### Address fields

| Field | Meaning |
| --- | --- |
| `entity_prefix` | Common portion of the address's entity IDs. Use discovery; it is not necessarily the street name. |
| `display_name` | Friendly text in messages; empty lets the app resolve it from HA. |
| `telegram_bot_id` | Bot profile: `default` keeps the existing Supervisor token; use the editor to select an additional bot. |
| `telegram_chat_id` | Optional destination; empty uses the selected bot’s default chat. That bot’s test mode overrides both. |
| `selected_group` | Empty follows all address groups. Select only a known applicable group. |

Example: for `sensor.dtek_krem_0123456789abcdef_outage_status`, the prefix is `dtek_krem_0123456789abcdef`. If a saved selected group disappears from the address, schedule processing waits for a valid selection rather than guessing.

For Kyiv and other operators, source group IDs remain visible even when the DTEK website hides group labels. Leave `selected_group` empty to follow every building group, or select the ID you know serves the apartment. The bot does not invent local variant numbers; when DTEK changes the assignment, the message shows the previous and new IDs. Regional HTTP access and operator selection belong to [DTEK Monitor](https://github.com/groove-max/ha-dtek-monitor), not this app.

<a id="power"></a>
## Configure actual power detection

Use the [mode selection table](README.md#power-detection) first. The following examples use placeholder entity IDs; replace them through discovery and your HA device pages.

### New setup: Home Assistant sensors

**Add profile** and **Configure** use the same four steps. They walk through the data source, Telegram, notifications and review. **Apply (Застосувати)** validates, saves and restarts. **Additional actions** contains import/export and saving without activation; **Tools** contains templates, discovery and diagnostics. Shared command-receiving preferences and fallback credentials are below the profile cards.

On the **Telegram** step, choose an existing bot or **Add another bot**. Enter its name and BotFather token in the dialog. Saving verifies the token and selects the bot for this profile. **Start saved settings** restarts the app using the settings already on disk; an unfinished profile stays in your browser draft. Other saved pending changes also take effect. Wait for the app to reconnect, send `/start` to the bot, then **Refresh recipients** and explicitly choose the recipient. A manual ID remains supported. The default bot token is still managed in the HA app configuration.

The **Review** step shows the account/address, bot, recipient name and ID, notifications, power sensors and their roles, voltage monitoring and reading-submission permissions. **Apply** saves all profiles and restarts the app. Save or discard an unfinished bot-token form first. Old power schemes remain under **Advanced: compatibility with older schemes**; existing settings are preserved. **All sections** opens the expanded editor when you need it.

After **Apply**, wait for **Settings applied**: the editor confirms that the app restarted with your saved settings. **Saved** alone does not mean they are running yet. If restarting fails or is not confirmed within three minutes, the editor keeps an error visible; your settings remain saved. You can retry **Apply** or restart **DTEK Telegram Bot** from HA's app page. You do not need to restart Home Assistant. You may reload the editor while waiting; new unsaved edits remain separate from the settings being applied.

Navigation, background refresh and a page reload preserve profile drafts. Unsaved bot tokens stay only in the current form and are never stored in browser storage. Selecting a discovered Telegram user does not grant access until you apply the profile.


For new sensor setups, use `power.mode: sources`: a binary status, voltage or frequency, with optional independent confirmation. Voltage display/quality monitoring is configured separately. See [Power sensors](docs/POWER.md) for setup, examples and limitations.

The examples below document compatible existing schemes. Upgrading preserves their sensor bindings, delays, MQTT topics and multiphase behavior. Switch to the new scheme explicitly in the editor when ready.

### One sensor: `voltage_only`

The sensor must measure grid-input **voltage in volts**, stay powered during an outage and report actual values, including zero. Its network/gateway and HA need backup power too. Configure periodic reporting even when voltage is unchanged. Do not put a frequency sensor in `voltage.entities`.

This is a complete runtime YAML example for one address. `voltage.enabled: false` disables separate voltage-quality alerts, not the measurements used for power detection:

```yaml
addresses:
  - entity_prefix: dtek_krem_0123456789abcdef
    display_name: Example building
    power:
      enabled: true
      mode: voltage_only
      loss_delay: 10
      restore_delay: 30
      telemetry_notifications: false
    voltage:
      enabled: false
      entities:
        - entity: sensor.inverter_ac_input_voltage
          label: L1
      present_above: 50
      max_age_seconds: 150
```

`loss_entity` and `loss_mqtt_topic` stay empty. `confirm_timeout` does not apply in this mode. If the sole sensor powers off with the mains, it remains usable for measuring presence, but its disappearance cannot establish an outage.

### Two sensors: `loss_plus_voltage`

Use a backed-up grid-loss sensor on the **same feed** plus a voltage meter such as ATORCH. The independent source must explicitly report grid loss: for example, an inverter's AC-input frequency below 1 Hz. Its unavailability is not a loss signal.

Replace the `power` and `voltage` sections within an address with this example:

```yaml
power:
  enabled: true
  mode: loss_plus_voltage
  loss_entity: sensor.inverter_ac_grid_frequency
  loss_state: "<1"
  loss_delay: 10
  confirm_timeout: 15
  restore_delay: 30
  telemetry_notifications: false
voltage:
  enabled: false
  entities:
    - entity: sensor.atorch_voltage
      label: L1
  present_above: 50
  max_age_seconds: 150
```

| Evidence | Result |
| --- | --- |
| Fresh low/zero voltage + fresh inverter grid-loss signal | Confirmed outage after the loss delay. |
| Low/zero voltage, inverter reports grid present or has no trustworthy reading | Unknown local power; no outage/recovery pair when voltage returns. |
| Fresh inverter grid-loss signal + unavailable/frozen older ATORCH reading | Confirmed outage after confirmation and loss delays. Either event can arrive first. |
| Grid-loss signal + a new positive voltage after that signal | Contradiction: the trigger cannot override the fresh voltage. |
| ATORCH unavailable, inverter still reports grid present | Unknown local power; no false outage. |
| Both sources stale/unavailable | Unknown, not confirmed loss. |
| Inverter returns, ATORCH remains unavailable | Wait for fresh voltage before announcing restoration. |
| Voltage and independent source report presence again after the restore delay | Announce restoration after a confirmed outage. Event-driven binary sources need no repeated report. |

Repeated unavailable reports do not restart the timers or turn a confirmed outage into a temporary data warning while the independent loss evidence remains fresh.

### Timing and freshness

Values in the examples are starting points for a source reporting roughly once a minute, **not universal device recommendations or defaults**.

| Setting | Default | Purpose |
| --- | --- | --- |
| `power.loss_delay` | 30 s | Stable absence required before a power-loss message. |
| `power.confirm_timeout` | 15 s | Confirmation grace for an unavailable or expired voltage report; fresh conflicting readings remain unknown. |
| `power.restore_delay` | 10 s | Stable valid presence before recovery. |
| `voltage.max_age_seconds` | 600 s | Maximum usable sample age; tune to measured reporting cadence. |
| `voltage.present_above` | 50 V | Voltage at/above this software threshold counts as present. |
| `power.telemetry_notifications` | `false` | Separate data-loss/recovery notices. Status still updates when off. |
| `power.telemetry_loss_delay` | 20 s | Delay before an optional data-loss notice. |

Fresh low/zero voltage can establish absence on its own in `voltage_only`. In `loss_plus_voltage`, whole-house loss also requires a fresh independent grid-loss signal; the loss delay starts only once both sources agree. Missing, malformed, negative, non-finite, restored or stale readings cannot establish absence on their own. A 5-second watchdog checks silent expiry. Unchanged but newly reported values remain usable; repeated samples do not restart debounce. Unknown or contradictory evidence interrupts a pending transition.

With the two-signal example, explicit secondary unavailability can confirm loss in about 15 + 10 seconds after receiving the independent loss signal, plus processing/watchdog time. If the meter keeps a positive value, the bot must also wait for that report to expire; a normal reporting pause is not disappearance. After a confirmed outage, periodic sources must report presence again at or after the restore delay. See [power detection and timing](docs/POWER.md) for the complete rules.

HA's `last_reported` (or `last_updated` fallback) records HA reporting, not a guaranteed new measurement at the device. A cloud integration repeatedly republishing cached values can still be misleading. The old `unavailable_as_missing` flag is accepted for compatibility but no longer turns missing data into an outage.

### MQTT independent source

For an MQTT loss sensor, optionally set `power.loss_mqtt_topic` to its exact state topic. The app passively subscribes through HA, ignores retained replay and requires a fresh live payload matching the entity. Wildcards are not accepted. The HA connection must allow `mqtt/subscribe` (administrator access). No broker username/password is needed in this app.

Use the device's active topic, not an obsolete retained topic. If HA needs a numeric template, `{{ value | float(none) }}` handles numeric text/bytes without turning invalid payloads into zero. This is configured on the HA MQTT sensor, not in a Telegram template. See [HA MQTT sensor behavior](https://www.home-assistant.io/integrations/sensor.mqtt/).

### Multiple phases

Use the compatible `voltage_only` or `loss_plus_voltage` scheme. `sources` combines observations of one line, not separate phases.

Add voltage entities with labels such as `L1`, `L2`, `L3`. `on` means all configured phases are present; `off` requires evidence that all are absent. `partial` means some power is present with other phases absent or unknown; the status distinguishes missing and unknown phases. Uncertain evidence never becomes a phase-loss alert. Use a loss witness only if it describes the same monitored feed/topology.

A previously confirmed outage survives a later data gap, so a valid recovery can still notify. The duration line is shown only for a fully observed period; it is omitted after a data gap or app downtime. See [duration in notifications](docs/POWER.md#duration-in-power-notifications).

<a id="notifications"></a>
## Choose notifications for the chat

Each feature has an `enabled` setting. `silent` suppresses Telegram's notification sound, **not the message**.

| Section | Function / main controls |
| --- | --- |
| `schedule_change` | Updated published outage schedule; empty schedules are only announced when publication coverage is sufficient. |
| `group_change` | Changed address groups and their schedule; avoids a duplicate schedule message for the same change. |
| `emergency` | DTEK outage start/end, reason and ETA changes. These are operator reports. |
| `upcoming_outage` | `minutes` ahead (default 10); `power_filter`: `always`, `only_when_available` (default), `only_when_missing`. |
| `power` | Power loss/restoration according to the selected mode; optional `phase_notifications`. |
| `voltage` | Optional low/high/normal alerts: defaults `low: 195`, `high: 245`, `hysteresis: 5`, `delay: 15`. |
| `status_message` | `pinned_edit` (default) or `send_new`; `pin`, `silent`, `update_interval` (300 s), `min_update_interval` (10 s). |

**Restoration time changes are silent.** With `emergency` enabled, a changed end of the ongoing hourly outage is announced immediately after its schedule notification, before image uploads. It is labelled “за графіком” (according to the schedule). A later operator update with the same time does not repeat it. This requires verified coverage and one common end for the relevant groups; emergencies and planned repair work continue to use the operator’s own forecast. Enable schedule-change notifications to receive the early schedule-based update.

**Images with schedule updates are enabled by default.** In the profile editor, open **Notifications → “Зображення «Усі групи»” (All-groups image)** to disable them for that address/account. The same switch applies when a group-change message includes its new schedule. The full text arrives first; the bot replies to it with the same table as **📊 All groups**, highlighting your building or personal group. It includes only the changed date(s): today, tomorrow, or both. Large tables arrive as albums of pages. Image follow-ups (including albums for today and tomorrow) are always sent without sound. The main text keeps the notification’s `silent` setting. Each image shows when it was generated. It stays a snapshot unless you enable automatic updates below.

If an image is unavailable, the text still arrives. A definite temporary Telegram rejection can retry the image without repeating the text or an accepted album. An uncertain delivery is not resent automatically. Images remain in the chat with automatic notifications when you navigate the menu.

**What changed in the schedule?** This feature is available in the `main` branch and will ship after Bot 0.5.0-rc9. Enable automatic schedule images to use it. Images you open from the bot menu show the current schedule without change highlights.

The legend below the grid explains the colours. **Pale red** marks added outage time, **pale green** marks cancelled time, and **amber** shows unchanged outages. If an outage moves from 12:00–15:00 to 12:15–15:30, only 12:00–12:15 turns green and 15:00–15:30 turns red. The list below shows the current interval, 12:15–15:30.

The first image sets the starting point. The bot compares confirmed intervals with the last image it successfully sent or updated for the same profile, recipient, group and date. It skips missing data and forecasts. Highlights stay visible as the time marker moves and after restarts, until the next schedule change.

**Keep the latest automatic graph current.** Enable **Notifications → “Оновлювати останній графік за сьогодні” (Update the latest graph for today)**. This separate feature is off by default. Choose **Оновлення зображення, хв**: 5 minutes by default, from 1 to 60. Image attachments and either schedule-change or group-change notifications must also be enabled.

The bot replaces the picture and caption in the latest automatic graph for **today**, including all its album pages. It moves the current-time line and fades elapsed time without posting another message. Only that profile’s recipient sees its own graph. Previous notifications and manual menu images are not updated. Tomorrow’s image starts updating when its date becomes today; yesterday’s images stop. The message references and update interval survive app restarts. After upgrading, tracking starts with newly delivered automatic graphs.

**Schedule changes do not wait for the timer.** When HA reports a change to today’s table, the latest image is updated in place, including changes to groups outside your building. The bot compares the actual daily table: repeated checks, new verification timestamps and tomorrow-only changes do not cause another upload. If the notification already included a fresh image, it is not edited again unnecessarily. The regular minute check also catches changes missed during a reconnect. The chosen interval remains the timer for moving the time marker after the last image update. Telegram retry limits still apply; edits create no new notification.

Updates read the integration’s current verified data without forcing extra DTEK refreshes. If data is unavailable, the image keeps its previous generation timestamp. A group change waits for a new matching notification; a deleted or uneditable message is not recreated. Telegram rate limits postpone the next attempt. The caption’s generation time remains the reference for the line, which can lag by the chosen interval.

Dates use **DD.MM.YYYY**, and timestamps use **DD.MM.YYYY HH:MM**, for example **06.11.2026 12:00**. Times remain in Ukraine’s schedule timezone, including daylight-saving changes; no city suffix is shown. Time-only axis labels and interval endpoints remain **HH:MM**.

YAML equivalents inside a profile:

```yaml
schedule_change:
  include_image: true
schedule_image:
  enabled: true
  update_interval: 300  # seconds; the editor shows minutes
```

Voltage recovery uses hysteresis: the reading must return inside the normal range by the configured margin. The bot sends a recovery notice only after its warning was confirmed as delivered; one incident produces one recovery notice, even after a restart. Missing voltage is handled by power monitoring. A single sensor is described as “Напруга в нормі”; phase names are added only when several voltage sensors are configured.

Recovery notices are **silent by default**, separately from low/high alerts. In the profile editor, open **Additional settings → Silent notifications** and use **Напруга в нормі** (`voltage.normal_silent: true`). **Низька / висока напруга** controls `voltage.silent`. Uncheck the recovery switch to enable its sound. For shared chats, start with a pinned status and only the alerts residents need. If using `dtek_only`, choose operator/power notification categories carefully to avoid describing the same event twice.

Schedules and local readings remain separate. During a DTEK failure, actual power detection can continue; saved schedules cannot drive automatic schedule/group/upcoming warnings.

An outage continuing across midnight is treated as one event. Splitting or joining
its calendar records, translating its title, or changing the timezone notation
does not trigger another schedule update. Comparisons keep groups separate and
use the same two-day range shown in the schedule message.

An advance warning is sent once per group and start time. A revised end time does
not restart the countdown notification; it appears in the pinned status and in a
schedule-change message when that feature is enabled. A changed start or a
different group remains a separate warning. Updating or restarting the app keeps
previous delivery acknowledgements, including uncertain Telegram outcomes.

With integration versions that supply publication coverage, the bot searches only
through the continuously verified range for the selected group(s). If an event
ends at that boundary, the warning and pinned status show that its end is unknown.
For example, today's schedule ending at midnight does not promise restoration at
00:00. These are scheduled times, never measurements of actual electricity.
Older integrations without coverage metadata retain their existing behavior.
Native timestamp sensors and the separate repair calendar do not automatically
enable new notifications; the bot continues to use the building's outage calendar.

<a id="templates"></a>
## Change message wording

Open **Tools → Templates**. Choose **Для кого змінюємо шаблон** (Who this template applies to): **Усі профілі** for a shared template, or a particular building/account for its own text. Pick the message type, edit, preview and save. Saving takes effect on the next message or status refresh without restarting the app.

A profile first uses its own template, then your shared template, then the built-in default. **Використовувати спільний** removes only that profile’s override; **Повернути стандартний** removes the shared override. Existing overrides remain shared after upgrading. All personal recipients of one profile use the same profile template. **Профіль для прев’ю** selects sample address/account data; when editing shared text it does not limit who receives the change.

Drafts stay separate by profile and message type, including when you switch profiles or reload the page in the same tab. Sending a test publishes a real message only to the selected bot’s test chat. Configure it first; the button never uses the production chat as a fallback.

<a id="sensor-templates"></a>
### Insert a Home Assistant sensor

No separate sensor list or manufacturer-specific setup is needed. In a profile’s template, click **＋ Вставити сенсор** or type `{{` to open suggestions. Search by name or entity ID, then choose a value, a value with its unit, or an attribute. Arrow keys and Enter select an item; Escape closes the suggestions. Preview uses the same sensor values and formatting rules as actual notifications.

For example, replace `sensor.battery_percent` with your own entity:

```jinja
🔋 Battery: {{ states('sensor.battery_percent') }}
```

**Value with unit** inserts a guarded unit expression, so an unavailable battery does not become `0%`. For custom wording:

```jinja
{% if has_value('sensor.battery_percent') %}
🔋 Battery: {{ states('sensor.battery_percent') | float | round(0) }}{{ state_attr('sensor.battery_percent', 'unit_of_measurement', '') }}
{% else %}
🔋 Battery: no data
{% endif %}
```

Supported helpers are `states('sensor.id', 'fallback')`, `state_attr('sensor.id', 'attribute', 'fallback')`, `has_value('sensor.id')` and `is_state('binary_sensor.id', 'on')`. Use literal entity IDs in quotes. Both `sensor` and `binary_sensor` are supported, with up to 32 distinct entities per message. These helpers are provided by this app; the full HA template environment and service calls are not exposed.

Missing, `unknown`, `unavailable` or unreadable values display **немає даних** by default; conditions or a fallback let you change this. Values are read when the message is generated, and sensor text cannot inject Telegram HTML. Reusable status messages pick up changes on their configured refresh; sensor changes do not trigger new outage or schedule notifications. The public `welcome` template cannot read home sensors.

The public introduction is the **Привітання · welcome** template: replace its text and links as desired. It is shared by all bots on this add-on and receives only `telegram_user_id`, never private account data. Its switch is under **General and service settings → Greeting for new users**; the standard GitHub introduction is enabled by default.

Templates use Jinja. Available context is shown in the editor and depends on the message. `group`, `groups`, `selected_group`, `old_group` and `new_group` contain the source IDs, including for Kyiv. `groups_public` stays `true` as a compatibility switch so existing templates show group headings and old/new IDs. To check whether DTEK itself displays labels on its website, use `group_labels_visible`; this metadata does not hide groups. Saved custom templates are not overwritten.

For `upcoming_outage`, `end_confirmed` tells whether the published schedule confirms
the end of that interval. When false, `end` contains `невідомо` instead of a
timestamp, so existing overrides do not receive a misleading midnight time.
The built-in template shows a separate unknown-end line. In an override, use
`{% if end_confirmed %}` to choose your own wording. Preview uses the same rules
as live warnings.

Keep separate lines for the heading, interval and explanatory notes. Jinja's whitespace trimming removes a newline after a block tag such as `{% endif %}`; preview the **rendered** text for all branches. An explicit `{{ '\n' }}` can preserve a required break.

Shared overrides are stored in `/data/templates/*.j2`; profile overrides live below `/data/templates/profiles/`. Back up the entire templates directory; both survive updates. Consequently, updating the app will not automatically fix an old custom template. `export_default_templates: true` copies defaults only when the files do not exist; leave it off unless you need those files.


<a id="battery-template-example"></a>
### Example: battery charge in an outage notification

1. Update the bot to **0.5.0-rc8 or later** in the HA app store and reload its web editor. An already compatible DTEK Monitor version can stay as it is.
2. Open **Інструменти → Шаблони**. Under **Для кого змінюємо шаблон**, select the building/account whose battery you want to show. Choose **Усі профілі** only if the same sensor should appear in every profile using that shared template.
3. Select **`power_lost`**. Keep the existing text and place the cursor at the end. Add a new line and a label such as `🔋 Battery charge: `.
4. Click **＋ Вставити сенсор**, search for your inverter/UPS/EcoFlow battery entity, choose **Значення з одиницею виміру**, and select it. Confirm that its unit is `%` and its current value is plausible. This does not require a separate `extra_sensors` configuration.
5. Click **Побудувати прев’ю**. Check the line break, label and value. **Надіслати тест** is optional and requires a configured test destination; preview sends nothing to Telegram.
6. Click **Зберегти шаблон**. The change applies on the next matching message without a restart. Make sure power-loss notifications themselves are enabled in the profile; editing their wording does not turn them on.

To paste an example instead, append the following to the existing template and replace **every occurrence** of `sensor.battery_level` with your own percentage sensor. The explicit newline keeps the battery on its own line even after Jinja conditionals:

```jinja
{{ '\n' }}🔋 Battery charge: {% if has_value('sensor.battery_level') %}{{ states('sensor.battery_level') }}%{% else %}no data{% endif %}
```

With a sensor value of `85`, the added line is `🔋 Battery charge: 85%`. If that sensor becomes unavailable, the line says `no data`; an outage notification can still be sent.

Each message type has its own template. Repeat the addition wherever you want it:

| Message | Template |
| --- | --- |
| Confirmed power loss / restoration | `power_lost` / `power_restored` |
| Changed schedule / no published outage intervals | `schedule_change` / `schedule_empty` |
| Changed outage group | `group_change` |
| Status: power on / off / partial / unknown | `status_on` / `status_off` / `status_partial` / `status_unknown` |
| Voltage low / high / normal again | `voltage_low` / `voltage_high` / `voltage_normal` |

For a battery shown in the status at all times, customize all four `status_*` templates. If automatic status is disabled, the personal **Стан** command still uses these templates. A battery value is display information: it does not become a new power-detection input or a battery-alert threshold.

<a id="testing"></a>
## Test without posting to the main chat

Personal profiles and their template tests can send only to an authorized recipient’s private chat; a shared test group is rejected. [Personal mode](docs/PERSONAL.md).

1. Choose a test destination: press **Start** in a private conversation, or add the bot to a test group/channel with the required permissions.
2. For the **Default bot**, set the Supervisor option `test_chat_id` and restart. This redirects all of that bot’s notifications to the test chat, preserving the existing behavior.
3. For an additional bot, set **Test chat** in its profile. **Send test** uses it immediately after the profile is saved. To redirect all notifications, also enable **Test mode**, then save and restart. Other bot profiles keep their own destinations.
4. In test mode, all sends, edits, pins and unpins use the test chat; only message IDs owned by its journal can be modified. Test mode requires a nonempty test chat.
5. Optional **Collect feedback** (`feedback_enabled`) records new posts visible to the bot in its test chat. It requires test mode, one collector per token and no webhook. Failure to start feedback is reported under **Telegram bots** without stopping other bots.
6. Stop any other instance using the same token. Journals are isolated under `/data/bots/<bot-id>/<mode>/telegram.sqlite`; address state is stored in separate route namespaces in `/data/state.json`.

Incoming feedback follows Telegram permissions/privacy. In a channel without a linked discussion, use administrator posts rather than expecting user replies. The collector does not import arbitrary old chat history.

The app keeps a local SQLite journal of outgoing text, API outcomes and relevant address/group context; feedback adds incoming messages. It retains up to 10,000 event records. Treat it as private data. Maintainers can inspect `telegram.sqlite` with read-only SQLite over SSH; this is delivery evidence, not proof that people read a message.

Explicit temporary send failures may be retried within a bounded window after rechecking relevance. Ambiguous network outcomes are recorded as uncertain rather than blindly resent. Telegram does not provide an exactly-once delivery guarantee here.

<a id="updates"></a>
## Backups, updates and moving to another HA

[Updates and rollback](docs/UPGRADING.md). Update the integration first if you want personal mode.

- Back up the app data and HA configuration, including `dtek_telegram_bot.yaml` and template overrides.
- Read the [changelog](CHANGELOG.md), update the app, then verify the active configuration and destination.
- To move addresses, export/import them or the configuration draft in the editor. This does not create HA entities or transfer any bot credentials. Configure the default token/chat separately, recreate additional profiles, check each address’s bot selection and remap entity IDs.
- Before leaving test mode, stop the test instance, clear `test_chat_id` for the default bot or disable **Test mode** for an additional profile, check its production destination and restart. Production resumes its own saved state; do not copy test message IDs or queued notifications into it.

The default Telegram token stays in Supervisor-managed options. Additional tokens are stored unencrypted in the app’s private `/data/telegram_bots.json` file with owner-only permissions (0600); they are not included in the editor’s JSON exports or diagnostics. App backups contain this private file. A fallback HA token may also be present in runtime YAML. Include these only in private backups. If a token is exposed, replace it through the service that issued it.

For unresolved problems, use the [troubleshooting table](README.md#troubleshooting), then open an issue with versions, mode, reporting cadence and sanitized relevant logs. Development details are in [Contributing](CONTRIBUTING.md).


<a id="ha-status-actions"></a>
## Trigger status from Home Assistant automations

**Available with Monitor 2.0.0-rc8 + Bot 0.5.0-rc9 or newer:** update both components. Bot 0.5.0-rc8 provides sensor templates only. No new thresholds or notifications are enabled automatically.

1. Configure the building/personal profile and its recipients. Select it in **Tools → Templates**, add your desired data to `status_on`, `status_off`, `status_partial`, `status_unknown`, and preview. All personal recipients share the profile’s template.
2. Restart HA after updating Monitor and restart the bot after updating the app. Allow up to 30 seconds, then open **Settings → Automations & scenes → Create automation**.
3. Add an HA trigger, for example **Numeric state**, your battery percentage sensor, **below 30**, lasting **1 minute**. Other entities and triggers work too. Numeric triggers fire on crossing the threshold; restarting HA/reloading automations resets a pending `for` duration.
4. Add a DTEK action and select **Bot profile** from the dropdown:
   - **Send current bot status** (`dtek_monitor.send_bot_status`) creates a separate message. Automatic status may remain disabled. **Silent** is enabled by default; turn it off if you want a notification sound.
   - **Refresh pinned bot status** (`dtek_monitor.refresh_bot_status`) updates the reusable message. Enable status in **Edit pinned message** (`pinned_edit`) mode for this profile first.
5. Save the automation. Running it manually performs the real action in the configured chats; it is not a preview. Test with your own private profile or a separate test profile.

The action uses current templates and all configured recipients of this profile. No token or arbitrary chat_id is accepted. Building and personal profiles use the same actions; private data cannot be redirected into a public chat. Administrators and HA automations may invoke them.

A sensor referenced in a template does not send messages by itself: the automation decides when to act. You can also trigger only a pinned refresh when a sensor changes. Configure thresholds, delays and recovery conditions in HA; do not substitute zero for `unknown`/`unavailable`.

For the battery example, replace the previous battery line in each status template with this block, using your own entity_id:

```jinja
{% set raw = states('sensor.battery_level') %}
{% set level = raw | float(none) %}
{{ '\n' }}{% if level is none or not (0 <= level <= 100) %}
🔋 Battery: no data
{% elif level <= 10 %}
🛑 Battery: {{ raw }}% — almost depleted!
{% elif level <= 20 %}
⚠️ Battery: {{ raw }}% — CRITICALLY LOW
{% elif level <= 30 %}
🔋 Battery: {{ raw }}% (Warning!)
{% else %}
🔋 Battery: {{ raw }}%
{% endif %}
```

These are formatting thresholds, not automatic triggers. HA’s numeric “below 30” is strict; the template warns at exactly 30% too. Use an HA template trigger if you need the action at exactly 30%. Low charge alone does not prove that the battery is switched off.

**Limits and diagnostics.** Pinned refresh keeps the profile’s minimum interval; separate sends allow one request per profile every 10 seconds. Over-frequent requests return an error. HA waits up to 60 seconds for the result. A disconnected add-on, missing profile, partial delivery or unconfirmed outcome appears in the automation trace. Check Telegram before resending. Expired requests are not replayed after reconnection. Receiving the same request again does not duplicate a send after restart; manually running the automation again is a new request.

If the profile list is empty, check both component updates, the running app and its HA connection, then reopen the action editor. Pinned refresh also filters out disabled statuses and `send_new` mode. Include `/data/status_action_instance` and `/data/status_actions.sqlite` in backups with the configuration: they preserve the app identity and duplicate-delivery protection.


<a id="battery-threshold-automation"></a>
### Ready example: alerts when crossing 50/30/20/10%

If you already have a script or automation with the desired thresholds, keep its triggers and conditions. Replace only its send action with **DTEK → Send current bot status**, choose the profile and turn off **Silent** if you want a notification sound.

To configure it from scratch in the automation editor:

1. Add a **State** trigger for your battery percentage sensor. Leave From/To and duration empty.
2. Add a **Template** condition with the code below. It uses the sensor that triggered the automation, so you do not repeat its entity_id:

```jinja
{% set old = trigger.from_state.state | float(none) if trigger.from_state else none %}
{% set new = trigger.to_state.state | float(none) if trigger.to_state else none %}
{{ old is not none and new is not none
   and 0 <= new < old <= 100
   and (old > 50 >= new or old > 30 >= new
        or old > 20 >= new or old > 10 >= new) }}
```

3. Add **DTEK → Send current bot status**, select the profile and sound preference, and save. The default **Single** execution mode is suitable.
4. Use the conditional battery text from the previous example in the bot’s four status templates, referencing the same battery entity.

51→50, 31→30, 21→20 and 11→10 each trigger a message. A jump from 35→9 creates one request showing the current critical level. 30→29, attribute-only updates and charging from 19→21 do not send. Initial state, `unknown`, `unavailable` and values outside 0–100 are skipped. After charging above a threshold, the next downward crossing can trigger again; add your own conditions if readings oscillate. Message text uses the current charge when the bot processes the request.

Do not test this with **Run actions** in a production chat: that button bypasses conditions and really sends the status. Inspect automation traces or use a separate test profile.
