# Calibration

Servos vary, so the pulse widths that put the needle on the dial ends are set on the assembled
gauge. They are saved on the device and survive restarts and firmware updates.

Use the web page (**Settings > Calibration**) or the matching Home Assistant entities:

<picture><source media="(prefers-color-scheme: dark)" srcset="images/web-ui-settings-dark.png"><img src="images/web-ui-settings.png" alt="The Calibration section of the web page's Settings" width="300"></picture>

| Setting | Default | What it sets |
|---|---|---|
| Pulse at center | 1500 us | Needle straight up (niceness 0) |
| Pulse at Coal end | 2300 us | Needle on the COAL end (niceness -10) |
| Pulse at Super Nice end | 650 us | Needle on the SUPER NICE end (niceness +10) |
| Assembly hold | off | Parks the servo at 1500 us so the horn can be fitted straight up |

Each pulse setting moves the needle live while you change it.

1. Fit the needle with Assembly hold on (see [assembly.md](assembly.md)), then turn it off.
2. Adjust **Pulse at center** until the needle points straight up.
3. Adjust **Pulse at Coal end** in small steps (5-20 us) until the needle sits on the COAL end of
   the scale.
4. Do the same with **Pulse at Super Nice end**.
5. Set Niceness to 0, +10, and -10 to check.

<picture><source media="(prefers-color-scheme: dark)" srcset="diagrams/dial-dark.svg"><img src="diagrams/dial.svg" alt="Dial: niceness -10 to +10 maps to -80 to +80 degrees; the dashed lines at plus or minus 84 degrees are where the needle meets the case" width="480"></picture>

**Approach the ends slowly.** The needle clears the case to about +/-84 degrees and there are no
end stops; driving past that can bend the needle or pop it off its press fit.

The defaults suit the printed gauge, where the servo sits so that a longer pulse turns the needle
toward COAL.

**Needle runs backward?** Some servos turn the other way. Swap the Coal and Super Nice values:
either end can be the one above the center pulse.

The servo releases its signal 1 second after each move, so it does not hum or jitter while it
waits.
