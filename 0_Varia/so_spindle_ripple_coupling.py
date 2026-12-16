"""Schematic of slow oscillation (SO) - spindle - ripple coupling.

Needs: numpy, scipy, matplotlib.   Run: python so_spindle_ripple_coupling.py
All signals and phase distributions are SIMULATED for illustration.
Phase convention: 0 deg = SO positive peak, +/-180 deg = SO trough.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, ConnectionPatch
from scipy.interpolate import PchipInterpolator

# ------------------------------------------------------------------ settings
OUT = Path(__file__).with_name("so_spindle_ripple_coupling.png")  # .svg/.pdf also work
SPINDLE_PHASE = -40      # SO phase (deg) at which the spindle peaks
SPINDLE_HZ = 13
SPINDLE_SD = 0.115       # spindle duration (s, SD of the envelope)
RIPPLE_HZ = 120
RIPPLE_SD = 0.010        # ripple duration (s, SD of the envelope)
KAPPA_SPINDLE = 2.0      # coupling strength, SO-spindle (0 = none)
KAPPA_RIPPLE = 2.5       # coupling strength, spindle-ripple
N_EVENTS = 500           # simulated events per circular plot

C_SO, C_SPINDLE, C_RIPPLE = "#A63A2B", "#2E7D4F", "#3B5FC0"
C_VECTOR, GREY = "#E0218A", "#5F5F5F"
BAND_DOWN, BAND_UP = "#DDE1E8", "#FCEFD2"

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 9, "axes.titlesize": 9, "xtick.labelsize": 7.5,
    "pdf.fonttype": 42, "svg.fonttype": "none", "savefig.dpi": 400,
})
SMALL = 8

# ------------------------------------------------------------------- signals
t = np.linspace(-1.15, 0.78, 20000)
# time (s) of SO phase landmarks: previous peak, trough, peak, next trough
knots_t = np.array([-1.25, -0.95, -0.45, 0.0, 0.50, 0.85])
knots_phase = np.array([-450, -360, -180, 0, 180, 290])
phase_of_t = PchipInterpolator(knots_t, knots_phase)
t_of_phase = PchipInterpolator(knots_phase, knots_t)
knots_amp = np.array([0.40, 0.40, 1.00, 0.62, 0.22, 0.22])


def amplitude(x):
    """Cosine-eased amplitude: flat at each landmark, so 0 deg is the true peak."""
    i = np.clip(np.searchsorted(knots_t, x, side="right") - 1, 0, len(knots_t) - 2)
    f = (x - knots_t[i]) / (knots_t[i + 1] - knots_t[i])
    return knots_amp[i] + (knots_amp[i + 1] - knots_amp[i]) * (1 - np.cos(np.pi * f)) / 2


def so(x):
    return amplitude(x) * np.cos(np.deg2rad(phase_of_t(x)))


t_spindle = float(t_of_phase(SPINDLE_PHASE))


def spindle_env(x):
    return np.exp(-0.5 * ((x - t_spindle) / SPINDLE_SD) ** 2)


def spindle(x):  # a trough sits at the centre of the spindle
    return -spindle_env(x) * np.cos(2 * np.pi * SPINDLE_HZ * (x - t_spindle))


ripple_times = t_spindle + np.arange(-2, 3) / SPINDLE_HZ  # spindle troughs


def ripple(x):
    return sum(spindle_env(c) * np.exp(-0.5 * ((x - c) / RIPPLE_SD) ** 2)
               * np.cos(2 * np.pi * RIPPLE_HZ * (x - c)) for c in ripple_times)


def composite(x):
    return so(x) + 0.36 * spindle(x)


# -------------------------------------------------------------------- layout
fig = plt.figure(figsize=(7.2, 5.3))
L, W = 0.085, 0.565
ax_so = fig.add_axes([L, 0.505, W, 0.435])
ax_sp = fig.add_axes([L, 0.245, W, 0.145])
ax_ri = fig.add_axes([L, 0.055, W, 0.115])
t_down0, t_up0, t_up1 = (float(t_of_phase(p)) for p in (-270, -90, 90))

for ax in (ax_so, ax_sp, ax_ri):
    ax.set_xlim(t[0], t[-1])
    ax.set_yticks([])
    ax.set_xticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.axvspan(t_down0, t_up0, color=BAND_DOWN, lw=0, zorder=0)
    ax.axvspan(t_up0, t_up1, color=BAND_UP, lw=0, zorder=0)

# ----------------------------------------------- top row: SO + spindle + phase
ax_so.plot(t, composite(t), color="black", lw=1.2)
ax_so.plot(t, so(t), color=C_SO, lw=1.6, ls=(0, (4, 1.5)))
ax_so.set_ylim(-1.35, 1.32)
ax_so.text((t_down0 + t_up0) / 2, 1.27, "Down-state", ha="center", va="top",
           weight="bold")
ax_so.text((t_up0 + t_up1) / 2, 1.27, "Up-state", ha="center", va="top",
           weight="bold")
ax_so.text(-1.14, 0.52, "Slow oscillation", color=C_SO)
ax_so.annotate("Spindle", (0.03, 0.86), (0.29, 0.92), color=C_SPINDLE,
               va="center", arrowprops=dict(arrowstyle="-", color=C_SPINDLE, lw=0.8))

# phase axis under the SO
ticks = [-180, -90, 0, 90, 180]
tick_t = [float(t_of_phase(p)) for p in ticks]
ax_so.spines["bottom"].set_visible(True)
ax_so.spines["bottom"].set_bounds(tick_t[0], tick_t[-1])
ax_so.spines["bottom"].set_color(GREY)
ax_so.set_xticks(tick_t, ["±180°", "−90°", "0°", "+90°", "±180°"])
ax_so.tick_params(axis="x", color=GREY, labelcolor=GREY, length=3)
ax_so.text((tick_t[3] + tick_t[4]) / 2, -1.60, "SO phase", color=GREY,
           fontsize=SMALL, ha="center", va="top")
for x in tick_t:
    ax_so.plot([x, x], [-1.35, so(x)], color=GREY, lw=0.6, ls=":", zorder=1)
ax_so.plot(tick_t[0], so(tick_t[0]), "o", mfc="white", mec=C_SO, ms=5, zorder=5)
ax_so.plot(tick_t[2], so(tick_t[2]), "o", mfc="white", mec=C_SO, ms=5, zorder=5)

# magnifier: a ripple nested in the central spindle trough
ax_zoom = fig.add_axes([0.512, 0.513, 0.128, 0.128 * 7.2 / 5.3])
ax_zoom.set_axis_off()
ax_zoom.set(xlim=(-1.04, 1.04), ylim=(-1.04, 1.04))
lens = Circle((0, 0), 1, fc="white", ec=GREY, lw=1)
ax_zoom.add_patch(lens)
u = np.linspace(-1, 1, 3000)
tz = t_spindle + u * 0.048
trough = -0.5 + 0.62 * (1 + spindle(tz))
ax_zoom.plot(u, trough, color=C_SPINDLE, lw=1.4, clip_path=lens)
near = np.abs(u) < 0.62
ax_zoom.plot(u[near], (trough + 0.27 * np.exp(-0.5 * ((tz - t_spindle) / RIPPLE_SD) ** 2)
             * np.cos(2 * np.pi * RIPPLE_HZ * (tz - t_spindle)))[near],
             color=C_RIPPLE, lw=1.1)
ax_zoom.text(0, 0.50, "Ripple", color=C_RIPPLE, ha="center", va="center")

y0 = float(composite(t_spindle))
ax_so.plot(t_spindle, y0, "o", ms=11, mfc="none", mec=GREY, mew=1, zorder=6)
for dy, angle in ((0.075, 112), (-0.075, 205)):
    a = np.deg2rad(angle)
    fig.add_artist(ConnectionPatch(
        (t_spindle + 0.012, y0 + dy), (np.cos(a), np.sin(a)), "data", "data",
        axesA=ax_so, axesB=ax_zoom, color=GREY, lw=0.7, ls="--"))

# ------------------------------------------- middle and bottom rows: filtered
ax_sp.plot(t, spindle(t), color=C_SPINDLE, lw=1.1)
ax_sp.plot(t, spindle_env(t) + 0.08, color=GREY, lw=0.9)
ax_sp.set_ylim(-1.15, 1.25)
ax_sp.text(-1.14, 0.25, "Spindle\n(thalamus)", color=C_SPINDLE, va="bottom")
ax_sp.text(0.30, 0.55, "Envelope", color=GREY, fontsize=SMALL)
ax_ri.plot(t, ripple(t), color=C_RIPPLE, lw=0.7)
ax_ri.set_ylim(-1.15, 1.15)
ax_ri.text(-1.14, 0.25, "Ripple\n(hippocampus)", color=C_RIPPLE, va="bottom")
for c in ripple_times[1:4]:  # ripples line up with spindle troughs
    fig.add_artist(ConnectionPatch((c, -spindle_env(c)), (c, spindle_env(c)),
                                   "data", "data", axesA=ax_sp, axesB=ax_ri,
                                   color=C_RIPPLE, lw=0.7, ls=":"))
ax_ri.plot([0.52, 0.72], [-0.85, -0.85], color="black", lw=1.5)
ax_ri.text(0.62, -0.7, "200 ms", ha="center", va="bottom", fontsize=SMALL)


# ---------------------------------------------------------- coupling arrows
def drive(ax_a, xy_a, ax_b, xy_b, sign, color, sign_at):
    """Arrow from one rhythm to the next with a circled + or - on it."""
    fig.add_artist(ConnectionPatch(
        xy_a, xy_b, "data", "data", axesA=ax_a, axesB=ax_b, color=color, lw=1.5,
        arrowstyle="-|>" if sign == "+" else "|-|,widthA=0,widthB=0.3",
        mutation_scale=10))
    p = fig.transFigure.inverted().transform(
        ax_a.transData.transform(xy_a)) * (1 - sign_at)
    p = p + fig.transFigure.inverted().transform(ax_b.transData.transform(xy_b)) * sign_at
    fig.text(*p, "+" if sign == "+" else "−", ha="center", va="center",
             fontsize=9, weight="bold", color=color,
             bbox=dict(boxstyle="circle,pad=0.12", fc="white", ec=color, lw=1))


drive(ax_so, (-0.575, -1.12), ax_sp, (-0.575, 0.30), "-", C_SO, 0.60)
drive(ax_so, (-0.655, -1.12), ax_ri, (-0.655, 0.35), "-", C_SO, 0.80)
drive(ax_so, (t_spindle, -0.62), ax_sp, (t_spindle, 1.22), "+", C_SO, 0.35)
drive(ax_sp, (0.17, -0.35), ax_ri, (0.12, 0.55), "+", C_SPINDLE, 0.5)

# ------------------------------------------------------------- circular plots
rng = np.random.default_rng(1)


def circle_plot(rect, mean_deg, kappa, color, title, labels, states):
    ax = fig.add_axes(rect, projection="polar")
    events = rng.vonmises(np.deg2rad(mean_deg), kappa, N_EVENTS)
    edges = np.linspace(-np.pi, np.pi, 25)
    n, _ = np.histogram(events, edges)
    h = n / n.max() * 0.93
    if states:  # colour the two halves like the bands on the left
        ax.bar(0, 1, width=np.pi, color=BAND_UP, zorder=0)
        ax.bar(np.pi, 1, width=np.pi, color=BAND_DOWN, zorder=0)
    ax.bar(edges[:-1], h, width=np.diff(edges), align="edge", color=color,
           alpha=0.65, ec="black", lw=0.5, zorder=2)
    r = np.mean(np.exp(1j * events))
    ax.annotate("", (np.angle(r), abs(r)), (0, 0), zorder=5,
                arrowprops=dict(arrowstyle="-|>", color=C_VECTOR, lw=2.2,
                                shrinkA=0, shrinkB=0))
    ax.set(ylim=(0, 1), yticks=[], axisbelow=True)
    ax.set_xticks(np.deg2rad([0, 90, 180, 270]), labels)
    ax.tick_params(axis="x", pad=-1, labelcolor=GREY)
    for lab, ha in zip(ax.get_xticklabels(), ("left", "center", "right", "center")):
        lab.set_ha(ha)
    ax.grid(color="0.8", lw=0.5)
    ax.spines["polar"].set(color=GREY, linewidth=1)
    ax.set_title(title, pad=7)
    return ax, r


R, S = 0.752, 0.175
cx = R + S / 2
ax1, r1 = circle_plot([R, 0.625, S, S * 7.2 / 5.3], SPINDLE_PHASE, KAPPA_SPINDLE,
            C_SPINDLE, "Spindles prefer the\nSO up-state",
            ["0°\npeak", "+90°", "±180°\ntrough", "−90°"], True)
ax2, r2 = circle_plot([R, 0.175, S, S * 7.2 / 5.3], 180, KAPPA_RIPPLE,
            C_RIPPLE, "Ripples prefer the\nspindle trough",
            ["0°\npeak", "+90°", "±180°\ntrough", "−90°"], False)
fig.text(cx, 0.560, "SO phase", ha="center", color=GREY, fontsize=SMALL)
fig.text(cx, 0.110, "Spindle phase", ha="center", color=GREY, fontsize=SMALL)
fig.text(cx, 0.045, "Arrow: mean phase;\nlength = coupling strength", ha="center",
         va="center", color="#B5146C", fontsize=SMALL)

fig.text(0.012, 0.955, "a", fontsize=11, weight="bold")
fig.text(0.700, 0.955, "b", fontsize=11, weight="bold")

fig.savefig(OUT, facecolor="white")
for name, r in (("SO-spindle", r1), ("spindle-ripple", r2)):
    print(f"{name}: mean phase {np.degrees(np.angle(r)):.0f} deg, "
          f"resultant length {abs(r):.2f}")
