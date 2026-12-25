"""Every module-level constant (and the color-mask predicates) shared by
core/runner.py and its mixins (runner_challenge/runner_blocks/...) -- split out mechanically so the mixins and the main class
read one namespace. Import via star (underscore-prefixed mask functions
need naming explicitly -- star imports skip them).
"""

# Nav > Play button: searched FULL-WINDOW now (no fixed region). It used to
# be boxed to the left nav strip (NAV_PLAY_REGION) as a speed/false-match
# optimization, but that assumed the button always lands in one exact spot --
# a layout shift (different window size, cutout mode, a game UI update) could
# put it outside the box and make every lobby check fail. Full-window is a
# wider scan but template matching still only accepts a real match by score
# (see vision.DEFAULT_THRESHOLD), so it's more robust for the same result.

# Recovery after a failed map search (see _spam_back_until_gone): repeatedly
# click Back until it's no longer found, rather than leaving the run stuck
# on whatever screen the failed search happened to end on.
BACK_SPAM_MAX_CLICKS = 8
BACK_SPAM_DELAY = 0.4
# Nested screens (map detail -> gamemode menu -> lobby) each have their own
# Back button -- a short poll after each click, not a one-shot check, so
# the NEXT screen's Back button gets a beat to render before concluding
# there isn't one and stopping a click early.
BACK_SPAM_CHECK_TIMEOUT = 1.5
# How many full lobby->Play->Story->map-search restarts to try (see
# _reach_map_selected) before giving up on this task entirely.
MAP_SELECT_RETRY_ATTEMPTS = 3
# How many times _run_task recovers to the lobby and retries a task from
# scratch after a mid-task failure (a stuck battle, a missed click, ...)
# before giving up on just that task and moving on to the next one -- so one
# bad match doesn't end an unattended overnight run.
TASK_RECOVERY_ATTEMPTS = 3

# Optional full-client refresh for long unattended runs. The runner only
# checks this at a completed-match boundary, so it never adds a polling loop
# or competes with the capture/input path while a match is active.
MEMORY_REFRESH_DEFAULT_HOURS = 4.0
MEMORY_REFRESH_MIN_HOURS = 1.0
MEMORY_REFRESH_MAX_HOURS = 12.0

# Fail-safe: losing the SAME map this many times in a row usually means
# something's actually wrong (a bad team loadout, a stuck client, a map
# that's genuinely too hard) rather than plain bad luck -- rather than just
# keep feeding it more attempts, the run leaves the stage and forces a full
# Roblox restart (the same deep-link rejoin a detected disconnect already
# uses, see _attempt_rejoin) before retrying the task fresh.
MAX_CONSECUTIVE_LOSSES_SAME_MAP = 3

# The Story card's position on the gamemode-select screen (after Play) is
# fixed -- unlike Play itself, nothing here needs to be found by image
# search, just clicked. Raid's card sits somewhere else on the same panel;
# rather than guess a second fixed coordinate, it's found by image search
# (raid.png) instead -- its crop is a colored word on a transparent-ish
# background, distinct enough for template matching, unlike the earlier
# story.png attempt (see Assets/ui/README.txt).
STORY_CLICK = (134, 244)

LOBBY_CHECK_TIMEOUT = 15.0   # how long to wait for the Play button to appear before giving up
STORY_SCREEN_TIMEOUT = 10.0  # Play's menu (Story/Raid) animates in, not instant
BACK_CONFIRM_TIMEOUT = 8.0   # how long to wait for nav_back after clicking Story, to confirm it landed
GAMEMODE_CLICK_TIMEOUT = 8.0  # how long to search for the Raid card once the menu's open
# A gamemode click can be misdirected onto a nearby player/invite control.
# Check immediately afterward and, if that opened a party overlay, dismiss
# it and retry the exact intended card instead of claiming navigation worked.
GAMEMODE_OVERLAY_CHECK_DELAY = 0.5
GAMEMODE_OVERLAY_RETRY_ATTEMPTS = 2
# A perfectly-matched Play click that never opens the gamemode menu is
# exactly the "click didn't register" focus flakiness _click_play's own
# activate_window() reassertion was already added for (see its comment) --
# still reported by some users even with that fix in place, so this retries
# the whole click instead of trusting one attempt, same idea as
# SOLO_START_RETRY_ATTEMPTS below.
PLAY_CLICK_RETRY_ATTEMPTS = 3
# Same "click didn't register" flakiness, but for the actual "start the
# round" click -- previously fired once with no verification at all, so a
# dropped click here left the run sitting on the Start Game confirmation
# forever while _wait_for_match_result was already off watching for a
# Victory/Defeat that could never come.
START_GAME_CLICK_RETRY_ATTEMPTS = 3
START_GAME_CLICK_VERIFY_SETTLE = 1.0  # after clicking, how long to wait before checking it's actually gone
START_GAME_BUTTON_WAIT_TIMEOUT = 5.0  # how long to poll for Start Game right after Pre Start hands off

# Stage-select screen (after picking a map): a fixed vertical list of rows,
# same x for every row, y stepping by one row height per stage -- Level 1
# through 5, then Infinite, then Mastery, in that fixed order (matches
# TASK_DATA.story.stages in ui/app.js). No image search needed for the rows
# themselves, just nav_select_stage to confirm the screen has loaded before
# clicking a computed position on it.
STAGE_SCREEN_TIMEOUT = 10.0
STAGE_ORDER = ["1", "2", "3", "4", "5", "Infinite", "Mastery"]
STAGE_CLICK_BASE = (235, 295)  # Level 1's click point
STAGE_ROW_HEIGHT = 76
# Infinite has been observed in two different layouts at the same normalized
# 1152x756 viewport: one where the legacy fixed click is centered, and a
# roughly 10%-larger panel where that X lands outside the row. Locate its
# distinctive infinity glyph inside the left stage column instead.
STORY_STAGE_VISUAL_IMAGES = {"Infinite": "stage_infinite"}
STORY_STAGE_SEARCH_REGION = (140, 120, 200, 560)
STORY_STAGE_MATCH_THRESHOLD = 0.82
STORY_STAGE_CLICK_ATTEMPTS = 3
STORY_STAGE_SELECTED_VERIFY_TIMEOUT = 2.0
STORY_STAGE_SELECTED_VERIFY_POLL = 0.15
STORY_STAGE_SELECTED_SAMPLE_HALF_SIZE = 24
STORY_STAGE_SELECTED_BLUE_MIN_FRACTION = 0.30

# Raid's stage-select screen only ever shows 3 Acts, spaced much further
# apart than Story's rows -- same screen (nav_select_stage), same confirm
# click, just a different row layout (matches TASK_DATA.raid.stages).
ACT_ORDER = ["1", "2", "3"]
ACT_CLICK_BASE = (235, 287)  # Act 1's click point
ACT_ROW_HEIGHT = 82

EVENT_SCREEN_TIMEOUT = 10.0  # how long to wait for the lobby's Event button (Auto Bounty's way in)

# Gamemodes whose card on the Play menu IS the whole selection -- no map
# carousel, stage row or difficulty picker, straight on to Select Stage and
# Start. Neither ships a reference crop yet: add one under this exact name via
# Settings > General > Image Manager. Mirrors TASK_DATA in ui/app.js.
CARD_ONLY_MODES = ("dimension_trial", "elemental_rift")
# Every mode the Task Queue can run (Challenge has its own tab and scheduler).
# CARD_ONLY_MODES are locked as "Coming soon": flip this to True AND remove
# comingSoon from both entries in ui/app.js's TASK_DATA to bring them back.
CARD_MODES_AVAILABLE = False
TASK_MODES = ("story", "raid") + (CARD_ONLY_MODES if CARD_MODES_AVAILABLE else ())

# Auto Bounty derives all objective clicks from the live board. These values
# only bound waits and the board's outer scroll gesture.
BOUNTY_SCREEN_TIMEOUT = 10.0
BOUNTY_DESTINATION_TIMEOUT = 10.0
BOUNTY_NAV_CLICK_ATTEMPTS = 3
BOUNTY_NAV_CLICK_VERIFY_TIMEOUT = 4.0
BOUNTY_CLICK_FOCUS_SETTLE = 0.2
BOUNTY_OBJECTIVE_FAILURE_ATTEMPTS = 3
BOUNTY_MAX_CLAIMS_PER_START = 12
BOUNTY_SCROLL_HOVER = (720, 650)
BOUNTY_HORIZONTAL_WHEEL_DELTA = -360
BOUNTY_HORIZONTAL_SCROLL_STEPS = 8
BOUNTY_SCROLL_SETTLE = 0.45
BOUNTY_MAX_OBJECTIVES_PER_START = 10
BOUNTY_SUMMON_BATCH_SIZE = 50
BOUNTY_SUMMON_MAX_BATCHES_PER_START = 20
BOUNTY_SUMMON_NAV_TIMEOUT = 12.0
BOUNTY_SUMMON_ANIMATION_DELAY = 3.0
BOUNTY_SUMMON_MENU_SETTLE = 1.5
BOUNTY_MYTHIC_DEFAULT_REROLLS = 20
BOUNTY_MYTHIC_MIN_REROLLS = 1
BOUNTY_MYTHIC_MAX_REROLLS = 100
BOUNTY_MYTHIC_REROLL_SETTLE = 0.8
BOUNTY_MYTHIC_REROLL_VERIFY_TIMEOUT = 4.0
BOUNTY_MYTHIC_REROLL_POLL = 0.25

# Infinite/Mastery are locked to Hard in-game with no picker shown for them
# (see ui/app.js's TASK_DATA.story comment) -- no difficulty click happens
# for those stages at all, so there's nothing to look up for them here.
SPECIAL_STAGES_NO_DIFFICULTY = ("Infinite", "Mastery")

# Regular Challenge is Story's own flow, just with the game picking a
# random one of these maps for you instead of you picking it -- so
# there's no map-select step to skip past, only a "which map did it land
# on" check once you're in. A map missing from this list is simply never
# recognized, so the run stalls on CHALLENGE_MAP_DETECT_TIMEOUT after
# teleporting in. Reference images live in Assets/ui/<map>.png
# (a different folder/purpose than Assets/maps/<map>.png, which is the
# scrolling map-CARD search used to pick a map by hand -- these instead
# confirm which map is already showing). Mirrors main.py's
# CHALLENGE_STORY_MAPS and ui/app.js's TASK_DATA.story.maps.
CHALLENGE_STORY_MAPS = ["Xyrus Academy", "City Z", "Kassen", "Nazarick"]
# Daily Challenge shows its map as a ~10px label rather than the art the
# image search above needs, so _detect_challenge_map_ocr falls back to
# reading it. One distinctive lowercase word per map, fuzzy-matched against
# the OCRed tokens -- a map missing an alias can never be named by that
# fallback, so this has to cover CHALLENGE_STORY_MAPS entirely.
# Pick the word that no other map shares, not just any word from the name.
CHALLENGE_MAP_OCR_ALIASES = {
    "Xyrus Academy": "xyrus",
    "City Z": "city",
    "Kassen": "kassen",
    "Nazarick": "nazarick",
}
# Words the map label carries that never identify a map ("Grounds - Act 1").
# Scored against an alias they are just noise that can out-rank the real
# match, so they are dropped before comparison.
CHALLENGE_MAP_OCR_STOPWORDS = frozenset({"act", "stage", "challenge", "daily"})
# Mirrors main.py's CHALLENGE_STAGE_SLOTS.
CHALLENGE_STAGE_SLOTS = ["1", "2", "3"]
# Fixed click points for the 3 Regular Challenge stage rows -- no image
# search needed, same idea as Story's STAGE_CLICK_BASE.
CHALLENGE_STAGE_CLICK = {"1": (460, 277), "2": (460, 400), "3": (460, 533)}
CHALLENGE_SCREEN_TIMEOUT = 10.0  # how long to wait for challenge_loaded after clicking the Challenge card
CHALLENGE_MAP_DETECT_TIMEOUT = 20.0  # how long to poll for a recognizable map after teleporting in

# Clicking the stage row fires an animation on
# the difficulty picker that immediately clicking it can outrun -- the click
# lands before the panel/toggle has actually settled into place.
DIFFICULTY_CLICK_DELAY = 1.0

RETURN_TO_LOBBY_CHECK_TIMEOUT = 2.5  # how long to poll for the "Return to Lobby" confirmation after Leave Stage
RETURN_TO_LOBBY_CLICK_RETRY_ATTEMPTS = 3
RETURN_TO_LOBBY_VERIFY_SETTLE = 1.0

# The stage-detail panel's Normal/Hard toggle and the Enter Matchmaking
# search region default in DEFAULT_COORDS (defined below, after the last
# click-point constant it collects) -- overridable per-run via the `coords`
# dict, sourced from Settings > Debug > Macro Coordinates.
MATCHMAKING_WAIT_TIMEOUT = 10.0
SOLO_START_TIMEOUT = 10.0  # Solo mode's direct Start button, in place of Enter Matchmaking

# Teleporting into the actual match can take a while (loading screen) --
# nav_unitmanager only renders once you're actually in-game, so waiting for
# it is the "did we teleport in" confirmation. Used for the repeat-cycle
# re-teleport (already-matched session, should be near-instant) and as
# Solo's per-attempt chunk -- see SOLO_TELEPORT_PER_ATTEMPT_TIMEOUT/
# _click_start_and_wait_teleport. NOT used for matchmaking's initial entry
# (see MATCHMAKING_TELEPORT_TIMEOUT below) -- that one's a genuinely
# different wait, not just a longer version of this one.
TELEPORT_IN_TIMEOUT = 30.0
# nav_unitmanager (the "teleport finished" confirmation above) is a HUD
# element -- it can render before the character/camera controller has
# actually finished attaching to the freshly-spawned avatar, which the Pre
# Start camera drag doesn't wait on or verify at all (it's a blind
# right-click-and-move sequence). Reported live, rarely: the camera drag
# fires a beat too early and the right-click-drag/scroll doesn't register
# that time. This settle is the fix -- see _run_prestart.
CAMERA_SETUP_SETTLE = 0.6
# The same "nav_unitmanager is up but the world isn't ready" problem, on the
# Repeat Stage path. A first entry gets CAMERA_SETUP_SETTLE plus the camera
# drag itself (a 730ms hold and its O taps) plus Team Loadout before any
# unit is placed -- seconds of incidental settling. A repeat skips all
# three and goes straight from "Teleported in-game" to Place Unit, with
# nothing between them.
#
# What that looks like when it goes wrong: every unit in the template
# aligning to the SAME large offset, out at the edge of the 38px search box
# (reported live: four units all at (18, 17), placing the whole team ~16px
# off). A uniformly displaced view is exactly what a map still settling
# into place reads as. Placement is the only Pre Start step that reads
# pixels off the world, so it is the one that notices.
REPEAT_ENTRY_SETTLE = 5.0
# Clicking Enter Matchmaking doesn't teleport you in on its own -- it only
# happens once the lobby actually FILLS with real players, which can take
# anywhere from seconds to several minutes depending on server population,
# nothing like Solo's near-instant teleport. Reusing TELEPORT_IN_TIMEOUT
# (30s) here was timing this out mid-legitimate-wait almost every time,
# which looked exactly like "clicked Enter Matchmaking, then just never
# did anything else."
MATCHMAKING_TELEPORT_TIMEOUT = 300.0
SOLO_START_RETRY_ATTEMPTS = 3
SOLO_TELEPORT_PER_ATTEMPT_TIMEOUT = 20.0  # generous per chunk -- a slow teleport shouldn't burn through attempts
TELEPORT_POLL_INTERVAL = 0.3
RECONNECT_IMAGE_NAMES = ("reconnect",)

# These used to be ("name", "name_2") lists of separately-named visual
# variants -- that whole mechanism now lives in the template folders
# themselves: every image in Assets/ui/<name>/ is tried as a variant of
# that one name (see vision.template_variant_paths), so each of these is
# back to a single searched name and adding another variant is "drop a
# .png in the folder" (or Settings > General > Image Manager), not a code
# change. Kept as tuples because every call site feeds them to
# vision.find_image_any/wait_for_image_any, which take a tuple of names.
# Mid-match lobby re-sync: nav_play only renders on the lobby, so seeing it
# from inside a match means we are not in one any more -- someone clicked
# Return to Lobby by hand, or the game ejected us. Confirmed over this many
# consecutive polls before acting, since aborting a live match is expensive
# and one frame caught mid-transition is not worth acting on.
LOBBY_RESYNC_CONFIRMATIONS = 2
# The same "are we actually on the lobby" question during a teleport wait, but
# that loop can run for five minutes on matchmaking and polls fast, so the
# check runs every Nth poll rather than every one -- a full-window search per
# tick would be real cost for a state that does not change that quickly.
# Counted in polls rather than seconds deliberately: the wait's timing is
# asserted tick-by-tick (see tests/test_runner_teleport.py), and reading the
# clock again here would change that shape for a rate limit that does not need
# wall time to be correct.
LOBBY_CHECK_EVERY_N_POLLS = 6

# AFK Chamber: the game can drop an idle client in here, and
# nothing about it reads as a disconnect or a lobby -- so the runner sat
# polling a screen that can never show Victory/Defeat until MATCH_RESULT_
# TIMEOUT.
# The banner is a fixed HUD element at the top centre, so it gets a band
# rather than a full-window scan: this check runs on EVERY result poll, and a
# whole-window template sweep at that rate is not worth it for a title that
# does not move. Optional, like nav_disband -- no afk_chamber.png just skips.
AFK_CHAMBER_REGION = (451, 30, 258, 38)
# The exit sits below the banner, at a fixed spot in the 1152x756 reference
# space -- same kind of measured constant as STORY_CLICK.
AFK_CHAMBER_EXIT_CLICK = (660, 716)
# The banner lingers while the exit animates, so re-clicking every poll would
# fight the transition the first click already started.
AFK_CHAMBER_CLICK_COOLDOWN = 5.0

NAV_PLAY_IMAGE_NAMES = ("nav_play",)
# mode -> (reference image names, label) for every card found by image search
# alone. Story is not here: it has a fixed-coordinate fallback.
GAMEMODE_CARDS = {
    "challenge": (("challenge",), "Challenge"),
    "raid": (("raid",), "Raid"),
    "dimension_trial": (("dimension_trial",), "Dimension Trial"),
    "elemental_rift": (("elemental_rift",), "Elemental Rift"),
}
STORY_IMAGE_NAMES = ("story",)
NAV_START_IMAGE_NAMES = ("nav_start",)
NAV_DISBAND_IMAGE_NAMES = ("nav_disband",)
PARTY_OVERLAY_IMAGE_NAMES = NAV_DISBAND_IMAGE_NAMES + ("invite_players_open",)
# Modals that cover the LOBBY rather than the gamemode menu -- the Update Log
# shown after a game update or a fresh login is the common one. Play renders
# behind it and still matches, so the click is found and lands on the modal
# instead: observed as three "nav_back not found -- still on the lobby,
# re-clicking Play" retries in a row while the patch notes sat on screen.
# Optional like nav_disband: no image means the check does nothing.
LOBBY_OVERLAY_CLOSE_IMAGE_NAMES = ("update_log_close",)
# 10 visual variants on file, all inside Assets/ui/priority_upgrade/ --
# every one tried per search, same folder-variant mechanism as above.
PRIORITY_UPGRADE_IMAGE_NAMES = ("priority_upgrade",)

# Roblox deep link used to rejoin after a detected disconnect -- reopens
# (or, if the client fully closed, relaunches) straight into this specific
# experience instead of leaving the run stuck on a Reconnect prompt forever.
PLACE_ID = "17282336195"  # Anime Guardians X
REJOIN_DEEPLINK = f"roblox://experiences/start?placeId={PLACE_ID}"

# Project links surfaced as link buttons on the match-result webhook (see
# runner._send_result_webhook) -- the community Discord, the source repo,
# and the creator's YouTube.
DISCORD_INVITE_URL = "https://discord.gg/cgua6CZDst"
GITHUB_REPO_URL = "https://github.com/Lumynith/Axolotl-AGX-Macro"
YOUTUBE_URL = "https://www.youtube.com/@Lumynith"
REJOIN_TIMEOUT = 90.0  # relaunching Roblox from scratch can take a while
REJOIN_POLL_INTERVAL = 2.0

# Whether Start Game is even present depends on being the party leader, so
# this is a quick presence check, not a long wait. Short on purpose: Start
# Game (when it exists at all) reliably renders in the same beat as
# nav_unitmanager -- by the time _wait_teleport_in already confirmed
# nav_unitmanager is up, Start Game is either already there too or it was
# never going to show up, so there's nothing to gain from waiting several
# more seconds to find that out.
START_GAME_CHECK_TIMEOUT = 1.5
NAV_CLICK_TIMEOUT = 8.0  # nav_settings / nav_search in the Auto Vote Start fallback
REPEAT_STAGE_MODAL_CLEAR_TIMEOUT = 5.0  # how long to wait for the Victory/Defeat banner to actually clear after Repeat Stage
REWARD_CARD_CLEAR_TIMEOUT = 6.0  # how long to spend dismissing "select upgrade card" before Repeat/Leave Stage
# Character/reward portraits on Victory can open a centered Obtainments
# modal. Its Close button stays in this middle-bottom band even when the
# underlying result panel and hotbar shift slightly.
RESULT_MODAL_CLOSE_REGION = (350, 500, 450, 110)
# The Victory/Defeat panel's reward row streams its items in one at a time, so
# the screenshot (and the Crow Relic drop check) used to be able to fire before
# they'd all rendered. A short settle lets the row finish populating first.
RESULT_CAPTURE_DELAY = 1.0
SETTLE_DELAY = 0.6  # lets a panel-open animation (e.g. Settings) finish before searching it

# A warning popup can block Start Game right after Pre Start (see
# _wait_out_start_game_warning) -- waited out instead of immediately
# treating a missing nav_start_game as "already started".
WARNING_WAIT_TIMEOUT = 10.0
WARNING_POLL_INTERVAL = 1.0

# Place Unit's opt-in tile search ("searchTile"): search a small box for a valid tile by its
# pixel color (see _find_valid_place_spot), click once a valid one's found,
# then verify. Replaced the old click-first-then-check-a-rejection-image-
# and-nudge approach -- this way a click only ever fires once a genuinely
# valid tile is confirmed, instead of firing blind and finding out after.
PLACE_VALID_PIXEL_TOLERANCE = 12  # each channel allowed to be this far under 0xff (white) -- antialiasing/compression can soften a genuinely-white tile just enough to miss an exact match
PLACE_SEARCH_BOX_SIZE = 38  # side length of the region captured/scanned around the saved spot (i.e. the saved spot +/-19px each way)
PLACE_PIXEL_SEARCH_SETTLE = 0.03  # brief settle after each move before capturing
# The placement-mode highlight overlay apparently needs to actually see the
# cursor move/hover, not just land on a coordinate -- a single move then one
# capture consistently found nothing even on spots that would have been
# valid a moment later. Small back-and-forth nudges (real relative moves,
# not a static cursor) keep prodding the game's own hover state along while
# repeatedly rescanning, up to PLACE_SEARCH_WIGGLE_TIMEOUT.
PLACE_SEARCH_WIGGLE_OFFSETS = [(2, 0), (-2, 0), (0, 2), (0, -2)]
PLACE_SEARCH_WIGGLE_TIMEOUT = 2.5
# When the in-place wiggle above never sees a valid tile, the cursor walks
# OUTWARD in rings around the saved spot, rescanning at each stop (see
# _spiral_search_place_spot) -- the in-place search's 38px box can't see a
# tile the game shifted further than ~19px away, which just read as
# "giving up" on every attempt. Ring radii chosen so each stop's scan box
# overlaps the previous ring's coverage (38px box on a 24px ring step).
PLACE_SPIRAL_RADII = (24, 48, 72)
PLACE_SPIRAL_MARGIN = 20     # stops this close to the window edge are skipped -- half a scan box + slack
PLACE_SPIRAL_TIMEOUT = 8.0   # hard budget for the whole outward search
PLACE_HOTKEY_SETTLE = 0.35  # after pressing the hotkey, before the pixel search starts sampling -- the
# placement-mode overlay (what actually turns a tile white/red) needs real time to render; sampling too
# soon reads the tile's normal color instead and finds neither valid nor blocked
# Holding Shift between blocks of the same unit keeps its phantom preview stuck
# to the cursor. Off: every unit gets its own deselect, hotkey and click.
QUICK_PLACE_SHIFT = False
# Placement click pacing (see _place_click) -- raise these if clicks still don't register.
PLACE_HOVER_SETTLE = 0.3  # cursor rests on the spot this long before the click
PLACE_CLICK_HOLD = 0.15   # how long the mouse button stays down
PLACE_UNIT_CLICK_SETTLE = 0.5   # lets the placement actually register before the next check
PLACE_UNIT_VERIFY_TIMEOUT = 2.0
PLACE_UNIT_VERIFY_ATTEMPTS = 3  # search-then-click retried up to this many times before giving up on verifying
# "Keep Placing" block toggle: re-run the WHOLE select->find->click->verify
# sequence (not just re-click a spot) until unit_exist confirms, capped so a
# genuinely-impossible placement (no gold, unit on cooldown, no valid tile
# anywhere) still moves on instead of looping forever.
PLACE_RETRY_UNTIL_PLACED_ATTEMPTS = 5
MAX_PLACEMENT_THRESHOLD = 0.85
UNIT_INFO_RESET_CLICK = (3, 3)  # near-empty corner of the Roblox screen -- closes the unit info panel after verifying
SCREEN_MIDDLE_CLICK = (576, 378)  # dead center of the 1152x756 game client area -- see FIXED_WIN_W/H in core.config

# Battle-phase Upgrade/Sell Unit blocks (see _run_battle_blocks_tick):
# selecting a unit needs a beat to actually open its info panel before the
# upgradeable/not_upgradeable search means anything.
BATTLE_BLOCK_CLICK_SETTLE = 0.3
# Drag block (Macro Manager > Setup > Drag): how many interpolated moves the
# held-button drag makes, and how long the whole drag takes in ms. Defaults
# mirror ui/app.js's BLOCK_TYPES.drag params; blocks saved before the params
# existed (or with them unset) fall back to these.
DRAG_DEFAULT_STEPS = 30
DRAG_DEFAULT_DURATION_MS = 600
# How long an Upgrade Unit block waits before retrying after finding
# not_upgradeable (not enough gold yet, on cooldown, ...) -- not a failure,
# just not ready, so it keeps its remaining `times` budget and tries again
# later rather than giving up or burning through a poll every second.
# Consecutive "not upgradeable" reads before giving up on a unit. At
# UPGRADE_RETRY_WAIT apart that is roughly 100 seconds -- long enough to
# ride out a slow-gold stretch, short enough that a maxed unit does not eat
# the rest of the match. Reset by any successful upgrade.
UPGRADE_MAX_IDLE_ATTEMPTS = 20

UPGRADE_RETRY_WAIT = 5.0
UPGRADE_PANEL_LOAD_TIMEOUT = 3.0  # how long to wait for the info panel to actually finish loading after clicking the unit

# Auto Upgrade Unit's priority menu (see _run_auto_upgrade_unit_tick):
# right-clicking "priority_upgrade" (an icon/label found on the selected
# unit's info panel) opens a context menu with Priority 1-6 stacked rows,
# then a Disable row one more row-height below Priority 6. The row
# positions are computed from priority_upgrade's OWN matched width/height
# (self-scaling if the UI ever renders at a different size) instead of a
# second set of fixed coordinates -- these multipliers are eyeballed
# proportions, not measurements off a real capture, so they're the first
# thing to adjust if the priority rows land off:
AUTO_UPGRADE_PRIORITY_ROW_HEIGHT_MULT = 1.35  # one row's height, as a multiple of priority_upgrade's own height
AUTO_UPGRADE_PRIORITY_FIRST_ROW_MULT = 1.8    # icon center down to Priority 1's row, same unit (its own height)
AUTO_UPGRADE_PRIORITY_X_OFFSET_MULT = 2.4     # icon center right to a row's click point, in multiples of its width
# Auto Upgrade Unit chains TWO nested UI transitions (select the unit ->
# its info panel opens, right-click -> the priority menu opens on top of
# that) before the priority-row click means anything -- BATTLE_BLOCK_CLICK_
# SETTLE (0.3s, tuned for Upgrade/Sell Unit's single info-panel open) was
# firing the next click before the second transition had actually
# rendered, reported as the whole block just "too fast" to work reliably.
# The priority control cycles on each left click and clears on a press-hold
# -- it is not a menu (see _run_auto_upgrade_unit_tick). Six is the highest
# priority the game offers, so asking for more can only over-cycle.
AUTO_UPGRADE_MAX_PRIORITY = 6
AUTO_UPGRADE_STEP_DELAY = 0.18   # between cycling clicks, so each registers
AUTO_UPGRADE_CLEAR_HOLD = 1.0    # press-and-hold that clears it back to off

AUTO_UPGRADE_CLICK_SETTLE = 0.6

# Click input searches for priority_upgrade after AUTO_UPGRADE_CLICK_SETTLE.
# That single check was reported missing panels that were merely slow: a unit
# placed as a wave spawns can still be rendering its info panel at 0.6s, and
# the block logged "not found -- skipping" against a panel that appeared a
# moment later. Poll to a deadline instead, the same shape _run_upgrade_unit_
# tick already uses for upgradeable/not_upgradeable (UPGRADE_PANEL_LOAD_
# TIMEOUT above) -- a panel that is already up still costs one search, so the
# common case is unchanged. Hotkey input deliberately never searches at all
# and is untouched by this.
AUTO_UPGRADE_PANEL_LOAD_TIMEOUT = 3.0
AUTO_UPGRADE_PANEL_POLL_INTERVAL = 0.15

# Team Loadout application (see _apply_team_loadout) -- H opens the panel,
# then Loadout 1-3 are stacked rows at a fixed position. 4+ exist in
# Creation's picker but aren't reachable yet without scrolling.
TEAM_PANEL_TIMEOUT = 5.0
# The first "Teams" click only opens the Load Team list; it does not select
# anything. Do not scroll/click a row until the list's own title is visible.
# A missed Teams click is retried as a Teams click, rather than incorrectly
# repeating row clicks against the still-closed Unit Manager screen.
TEAM_LOADOUT_OPEN_RETRY_ATTEMPTS = 3
TEAM_LOADOUT_OPEN_THRESHOLD = 0.85
TEAM_LOADOUT_OPEN_SETTLE = 0.5
# Clicking the Loadout row is what actually equips the team for the match --
# if Confirm never shows up afterward (a dropped click, same flakiness class
# as START_GAME_CLICK_RETRY_ATTEMPTS/SOLO_START_RETRY_ATTEMPTS), the run
# must NOT just carry on into Start Game with no team applied (a guaranteed
# loss, confirmed from a real report) -- retried instead, up to this many
# attempts, before actually giving up and failing Pre Start over it.
TEAM_LOADOUT_CONFIRM_RETRY_ATTEMPTS = 3
# Clicking a Loadout row makes the Confirm button SLIDE UP into place, and
# it's still animating for a beat afterward -- searching for "confirm"
# immediately finds it mid-slide, so the click lands where the button WAS a
# fraction of a second ago instead of where it comes to rest, missing it
# entirely (verified from a real test: a 2s wait here fixed it). Settle here
# first so the button has stopped moving before it's located, so the found
# position is the final one.
TEAM_LOADOUT_CONFIRM_SETTLE = 2.0
TEAM_LOADOUT_CLICK_1 = (800, 324)  # Loadout 1's row
TEAM_LOADOUT_ROW_HEIGHT = 126
TEAM_LOADOUT_MAX_SUPPORTED = 8
# The configured X is the old button-edge coordinate. The current green
# Load Team button spans roughly x=792..911; move 50px inward so the click
# lands at its center instead of on a bevel that intermittently ignores it.
TEAM_LOADOUT_BUTTON_CENTER_X_OFFSET = 50
# Loadouts 4-8: hover the actual scrollbar (not a row button) and wheel down.
# Live 1152x756 measurements: each notch shifts the list by 100px and current
# rows are 137px apart. Seven notches reaches the bottom; the last slot's
# button is clipped by the panel but remains clickable at y=579.
TEAM_LOADOUT_SCROLLBAR_HOVER = (927, 400)
TEAM_LOADOUT_WHEEL_DELTA = -120
TEAM_LOADOUT_WHEEL_MAX_STEPS = 7
TEAM_LOADOUT_WHEEL_ROW_SHIFT = 100
TEAM_LOADOUT_CURRENT_ROW_HEIGHT = 137
TEAM_LOADOUT_VISIBLE_BOTTOM_Y = 579
TEAM_LOADOUT_SCROLL_HOVER_SETTLE = 0.08
TEAM_LOADOUT_WHEEL_INTERVAL = 0.15
TEAM_LOADOUT_SCROLL_SETTLE = 0.5

# Wait for Wave (see _run_wait_wave_tick) -- the "<current> / <max> wave"
# HUD badge, in the docked game window's own client coordinates.
WAVE_REGION = (467, 21, 104, 61)
# OCR here is several real Tesseract subprocess spawns (see core.wave/
# core.ocr's multi-mask sweep) -- checked on this cadence, not every single
# Battle-tick poll, so a long wait for a distant wave doesn't spend most of
# its time re-running OCR against a number that hasn't changed yet.
WAIT_WAVE_POLL_INTERVAL = 2.0
# New Infinite tasks default to a bounded run instead of silently running
# forever. The Task builder exposes this value per task.
DEFAULT_INFINITE_WAVE_LIMIT = 20
# Default for a new "Leave at Minute" battle block -- how many minutes into the
# match it waits before leaving to the lobby (clicks nav_todalobby -> return).
DEFAULT_LEAVE_AT_MINUTES = 10
# Never let one OCR frame end an Infinite run.
INFINITE_WAVE_LIMIT_CONFIRMATIONS = 2

# EVERY fixed click point/row layout the runner uses, as overridable
# settings (Settings > Debug > Macro Coordinates -- mirrors main.py's
# MACRO_COORD_DEFAULTS): a game update shifting any of these needs a number
# changed (or re-picked from a screenshot) in Settings, not a code change.
# Values come from the tuple constants above where one exists -- those stay
# the documented single source of each default; this dict is the runtime
# override surface (merged with the user's saved values in _run, read via
# self._coords/_cxy). All in the docked window's 1152x756 client space.
DEFAULT_COORDS = {
    "difficulty_normal_x": 362, "difficulty_normal_y": 423,
    "difficulty_hard_x": 407, "difficulty_hard_y": 426,
    "matchmaking_region_x": 277, "matchmaking_region_y": 543,
    "matchmaking_region_w": 437, "matchmaking_region_h": 45,
    "story_click_x": STORY_CLICK[0], "story_click_y": STORY_CLICK[1],
    "stage_row_x": STAGE_CLICK_BASE[0], "stage_row_y": STAGE_CLICK_BASE[1],
    "stage_row_height": STAGE_ROW_HEIGHT,
    "act_row_x": ACT_CLICK_BASE[0], "act_row_y": ACT_CLICK_BASE[1],
    "act_row_height": ACT_ROW_HEIGHT,
    # MACRO_COORD_DEFAULTS.
    "challenge_stage_1_x": CHALLENGE_STAGE_CLICK["1"][0], "challenge_stage_1_y": CHALLENGE_STAGE_CLICK["1"][1],
    "challenge_stage_2_x": CHALLENGE_STAGE_CLICK["2"][0], "challenge_stage_2_y": CHALLENGE_STAGE_CLICK["2"][1],
    "challenge_stage_3_x": CHALLENGE_STAGE_CLICK["3"][0], "challenge_stage_3_y": CHALLENGE_STAGE_CLICK["3"][1],
    "team_loadout_x": TEAM_LOADOUT_CLICK_1[0], "team_loadout_y": TEAM_LOADOUT_CLICK_1[1],
    "team_loadout_row_height": TEAM_LOADOUT_ROW_HEIGHT,
    # Optional manual point inside the Unit Manager's Teams button. None
    # keeps the normal image-match center click; Settings > Debug can fill
    # this from a live screenshot when a user's button needs a lower/safer
    # click point than the matched crop's center.
    "team_button_x": None, "team_button_y": None,
    "screen_middle_x": SCREEN_MIDDLE_CLICK[0], "screen_middle_y": SCREEN_MIDDLE_CLICK[1],
    "unit_info_reset_x": UNIT_INFO_RESET_CLICK[0], "unit_info_reset_y": UNIT_INFO_RESET_CLICK[1],
    "daily_challenge_tab_x": 250, "daily_challenge_tab_y": 315,
    "daily_challenge_stage_x": 650, "daily_challenge_stage_y": 360,
}

# Victory/Defeat: no fixed timeout makes sense for "how long can a battle
# run", so this is a generous safety net (30 min), not an expected duration --
# polled slowly since there's no rush to notice a screen that, once it
# appears, just sits there until acted on.
MATCH_RESULT_TIMEOUT = 1800.0
MATCH_RESULT_POLL_INTERVAL = 1.0


# ── Auto Crafting (interleaved, see core.runner_crafting) ──
# The sprites the crafter knows how to make, in the default priority order the
# UI shows them in. Each string is BOTH the settings key AND an image name --
# the sprite's icon in the crafting menu, matched from Assets/ui/<name>/ (the
# user supplies these; an unmatched icon is simply skipped at run time). Add a
# sprite here and it flows through the whole feature (defaults, UI, runner)
# with no other change but its image.
CRAFT_SPRITES = ["sprite_rainbow", "sprite_red", "sprite_yellow", "sprite_green",
                 "sprite_blue", "sprite_purple", "sprite_pink"]
CRAFT_SPRITE_LABELS = {
    "sprite_rainbow": "Rainbow", "sprite_red": "Red", "sprite_yellow": "Yellow",
    "sprite_green": "Green", "sprite_blue": "Blue", "sprite_purple": "Purple",
    "sprite_pink": "Pink",
}
CRAFT_DEFAULT_EVERY = 20  # trigger a crafting pass after this many qualifying wins by default

# The sprite icons all live in one scrollable panel in the crafting menu --
# restrict the per-sprite icon search to that panel (reference-space
# x, y, w, h) so a sprite is only matched where it actually appears, not
# anywhere else on screen. Only the sprite-icon lookup uses this; the menu
# anchor / Max / input / Craft / insufficient searches stay full-screen.
CRAFT_SPRITE_REGION = (246, 241, 221, 340)
CRAFT_EVERY_MIN = 1
CRAFT_EVERY_MAX = 999
CRAFT_AMOUNT_MAX = 9999  # cap a per-item typed quantity at something sane

# Timeouts for each crafting step (seconds).
CRAFT_AREA_TIMEOUT = 10.0          # the Area menu / Crafting button showing up
CRAFT_LOAD_TIMEOUT = 60.0          # the crafting area world finishing loading (nav_play back on screen)
CRAFT_LOAD_SETTLE = 1.5            # extra wait AFTER nav_play reappears (area loaded) before pressing E --
                                   # nav_play showing means the world's up, but the character/controls need
                                   # a beat more to actually accept the E keypress
CRAFT_MENU_TIMEOUT = 15.0          # the E menu fully opening (craft_menu anchor)
CRAFT_ITEM_TIMEOUT = 4.0           # a sprite icon / Max / input / Craft button appearing
CRAFT_INSUFFICIENT_TIMEOUT = 2.0   # how long to watch for the insufficient-items warning after clicking Craft


# Auto Fuel is clock-driven rather than win-driven. Each resource keeps its
# own successful-refill timestamp so one failed station never makes the other
# repeat early or wait another full cycle.
FUEL_RESOURCES = ("resource_drill", "gold_mine")
FUEL_PATH_KEYS = (
    "hub_to_resource_drill",
    "hub_to_gold_mine",
    "resource_drill_to_gold_mine",
)
FUEL_UNIT_SECONDS = 5 * 60
FUEL_MIN_SAFETY_SECONDS = 5 * 60
FUEL_SAFETY_RATIO = 0.04
FUEL_INTERVAL_SECONDS = 8 * 60 * 60
FUEL_INTERVAL_MINUTES_MIN = 1
FUEL_INTERVAL_MINUTES_MAX = 10080  # 7 days
FUEL_RETRY_SECONDS = 5 * 60
FUEL_AMOUNT_MAX = 100
FUEL_AREA_TIMEOUT = 10.0
FUEL_LOAD_TIMEOUT = 60.0
FUEL_LOAD_SETTLE = 1.5
FUEL_CLICK_DELAY = 1.2
FUEL_ACTION_TIMEOUT = 15.0
FUEL_CONFIRM_TIMEOUT = 20.0
FUEL_CLOSE_TIMEOUT = 2.0


def fuel_interval_override_seconds(minutes) -> int:
    """Return a user override interval in seconds, clamped to the allowed range."""
    if minutes == 0:
        return 0
    return min(FUEL_INTERVAL_MINUTES_MAX, max(FUEL_INTERVAL_MINUTES_MIN, minutes)) * 60


def fuel_refill_interval_seconds(amount) -> int:
    """Return a safe refill interval for Max or a numeric fuel amount."""
    if str(amount).lower() == "max":
        return FUEL_INTERVAL_SECONDS

    try:
        units = min(FUEL_AMOUNT_MAX, max(1, int(amount)))
    except (TypeError, ValueError):
        return FUEL_INTERVAL_SECONDS

    coverage = units * FUEL_UNIT_SECONDS
    safety = max(FUEL_MIN_SAFETY_SECONDS, int(coverage * FUEL_SAFETY_RATIO))
    return max(FUEL_UNIT_SECONDS, coverage - safety)

