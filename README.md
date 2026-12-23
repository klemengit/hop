# hop

Instant space switcher for [hc-tui](https://github.com/followcat/hc-tui) (herdr-core) on Hyprland.

One resident process waits in its own foot window (app-id `hop`) in the hidden
workspace `special:hop`. A key never starts a program: Hyprland pokes the running
process over a unix socket and it shows its window at once.

## Keys

| Keys | What |
|---|---|
| `Alt+↑/↓` | hc-tui switches space as usual; while Alt is held the list shows and follows. Let go of Alt and it hides. |
| `Alt+Space` | The list, focused, on the space you were on before (`Enter` swaps back). Type a row's key to jump, `j/k` move, `l`/`Enter` go, `h`/`Esc` close. |

One row per hc-tui space: key, state, name, its tabs (`1● 2◐ 3·`), what it does or its
session title, and how long ago its state changed. The space you are on says **here**.
States: `◐` needs you · `✗` failed · `●` working · `✓` done · `·` idle.

A space with several tabs: its key jumps to the active tab and the list stays for 0.6 s,
so a digit can pick another tab.

Keys come from the space names: the first letters of the word that tells a name apart from
its neighbours, as short as they can be while unique. `h j k l q` are never used. Spaces on
other machines use capitals and are listed under the machine's name.

## Install

Needs Python 3.11+, foot, Hyprland (Lua config), herdr-core (`hc`) and
[perchd](https://github.com/klemengit/perchd) (hop writes the hc-tui layout with `perchd.hcdoc`).

```sh
git clone https://github.com/klemengit/hop ~/.local/share/hop
ln -s ~/.local/share/hop/hop ~/.local/bin/hop
```

In `~/.config/hypr/` (Lua):

```lua
local hop_bin = os.getenv("HOME") .. "/.local/bin/hop"
hl.window_rule({ name = "hop", match = { class = "^hop$" }, float = true, center = true, size = "760 480",
                 no_initial_focus = true, no_anim = true, no_dim = true })
hl.on("hyprland.start", function () hl.exec_cmd(hop_bin .. " start") end)

local hop_armed = false
for _, key in ipairs({ "up", "down" }) do
    hl.bind("ALT + " .. key, function ()
        hop_armed = true
        hl.exec_cmd(hop_bin .. " step")
    end, { non_consuming = true })
end
hl.bind("ALT + SPACE", hl.dsp.exec_cmd(hop_bin .. " pick"))

-- Alt release (left Alt 64, right Alt 108; state 0 = released)
hl.on("input.keyboard.key", function (code, _, state)
    if hop_armed and state == 0 and (code == 64 or code == 108) then
        hop_armed = false
        hl.exec_cmd(hop_bin .. " release")
    end
end)
```

## Settings

`~/.config/hop/config.toml`, read each time the list opens:

```toml
start = "previous"   # or "waiting": start on a space that needs you, else the current one
```

## Debugging

- `python3 test_hop.py` checks rows and keys.
- `hop dump` prints the list and where hop thinks you are.
- `~/.local/state/hop/hop.log` is hop's log; `hop stop` then `hop start` restarts it.
