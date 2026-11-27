import os
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# 1. Load & Validate Data
# ---------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "inquiries.csv")
CHARTS_DIR = os.path.join(BASE_DIR, "charts")
os.makedirs(CHARTS_DIR, exist_ok=True)

df = pd.read_csv(DATA_PATH)
df["date_received"] = pd.to_datetime(df["date_received"])
df["is_booked"] = (df["status"] == "Booked").astype(int)
df["response_bucket"] = pd.cut(
    df["first_response_hours"],
    bins=[0, 1, 6, 24, np.inf],
    labels=["<= 1 hr", "1-6 hrs", "6-24 hrs", "> 24 hrs"],
    include_lowest=True,
)

assert len(df) == 72, f"Expected 72 rows, found {len(df)}"
assert df["quoted_amount_usd"].isna().sum() == 0, "Missing quoted_amount_usd values"
assert df["first_response_hours"].isna().sum() == 0, "Missing first_response_hours values"

# ---------------------------------------------------------
# 2. Descriptive Funnel & Revenue Summary
# ---------------------------------------------------------
total_inquiries = len(df)
total_booked = int(df["is_booked"].sum())
overall_conv_rate = total_booked / total_inquiries
total_quoted = df["quoted_amount_usd"].sum()
total_realized = df["realized_revenue_usd"].sum()

channel_summary = (
    df.groupby("source_channel", observed=False)
    .agg(
        inquiries=("inquiry_id", "count"),
        booked=("is_booked", "sum"),
        conversion_rate=("is_booked", "mean"),
        median_resp_hrs=("first_response_hours", "median"),
        quoted_usd=("quoted_amount_usd", "sum"),
        realized_usd=("realized_revenue_usd", "sum"),
    )
    .sort_values(by=["realized_usd", "conversion_rate"], ascending=False)
)

response_summary = (
    df.groupby("response_bucket", observed=False)
    .agg(
        inquiries=("inquiry_id", "count"),
        booked=("is_booked", "sum"),
        conversion_rate=("is_booked", "mean"),
        realized_usd=("realized_revenue_usd", "sum"),
    )
)

# ---------------------------------------------------------
# 3. Statistical Hypothesis Tests (BS Statistics Rigor)
# ---------------------------------------------------------
ct_channel = pd.crosstab(df["source_channel"], df["is_booked"])
chi2_stat, p_chi2, dof_chi2, expected_freq = stats.chi2_contingency(ct_channel)
n_total = ct_channel.to_numpy().sum()
min_dim = min(ct_channel.shape) - 1
cramers_v = np.sqrt(chi2_stat / (n_total * min_dim))
min_expected = expected_freq.min()

resp_booked = df.loc[df["is_booked"] == 1, "first_response_hours"]
resp_not_booked = df.loc[df["is_booked"] == 0, "first_response_hours"]
u_stat, p_mw = stats.mannwhitneyu(resp_booked, resp_not_booked, alternative="two-sided")

n1, n2 = len(resp_booked), len(resp_not_booked)
rank_biserial = 1 - (2 * u_stat) / (n1 * n2)

print("=" * 68)
print("FUNNEL, LEAD QUALITY & QUOTE-TO-CLOSE STATISTICAL REPORT")
print("=" * 68)
print(f"Total Inquiries   : {total_inquiries}")
print(f"Total Booked      : {total_booked} ({overall_conv_rate:.1%})")
print(f"Total Quoted      : ${total_quoted:,.0f}")
print(f"Realized Revenue  : ${total_realized:,.0f}")
print("-" * 68)
print("\nCHANNEL PERFORMANCE:")
print(channel_summary.to_string(float_format=lambda x: f"{x:.2f}"))

print("\nRESPONSE TIME BUCKET PERFORMANCE:")
print(response_summary.to_string(float_format=lambda x: f"{x:.2f}"))

print("-" * 68)
print("TEST 1: CHI-SQUARE TEST OF INDEPENDENCE (Channel x Booked Status)")
print(f"  Chi2 = {chi2_stat:.4f}, df = {dof_chi2}, p-value = {p_chi2:.6f}")
print(f"  Cramer's V = {cramers_v:.4f} | Minimum Expected Cell Count = {min_expected:.2f}")

print("\nTEST 2: MANN-WHITNEY U TEST (First Response Hours: Booked vs. Non-Booked)")
print(f"  Booked median = {resp_booked.median():.2f} hrs (n={n1})")
print(f"  Non-booked median = {resp_not_booked.median():.2f} hrs (n={n2})")
print(f"  U = {u_stat:.1f}, p-value = {p_mw:.6e}, Rank-Biserial r = {rank_biserial:.4f}")
print("=" * 68)

# ---------------------------------------------------------
# 4. Presentation-Ready Charts (Dark Editorial + Gold Accent)
# ---------------------------------------------------------
plt.rcParams.update({
    "figure.facecolor": "#111111",
    "axes.facecolor": "#181818",
    "axes.edgecolor": "#3A3324",
    "axes.labelcolor": "#F3EFE6",
    "xtick.color": "#D6CFC2",
    "ytick.color": "#D6CFC2",
    "text.color": "#F3EFE6",
    "font.size": 10,
    "axes.titleweight": "bold",
    "axes.titlesize": 13,
})
GOLD = "#D4AF37"
MUTED_GOLD = "#8E762A"
SLATE = "#6E7681"
CREAM = "#F3EFE6"

fig, ax = plt.subplots(figsize=(8.5, 4.8), dpi=300)
ch_sorted = channel_summary.sort_values("conversion_rate", ascending=True)
bars = ax.barh(ch_sorted.index, ch_sorted["conversion_rate"] * 100, color=GOLD, height=0.58)
ax.set_xlim(0, 115)
ax.set_xlabel("Booking Conversion Rate (%)")
ax.set_title(f"Booking Conversion by Channel (Chi2 = {chi2_stat:.2f}, p = {p_chi2:.4f})")
ax.grid(axis="x", linestyle="--", alpha=0.2, color=CREAM)
for bar, (_, row) in zip(bars, ch_sorted.iterrows()):
    pct = row["conversion_rate"] * 100
    ax.text(
        pct + 2.0,
        bar.get_y() + bar.get_height() / 2,
        f"{pct:.1f}% ({int(row['booked'])}/{int(row['inquiries'])})",
        va="center",
        ha="left",
        fontsize=9,
        color=CREAM,
    )
fig.tight_layout()
fig.savefig(os.path.join(CHARTS_DIR, "01_conversion_by_channel.png"))
plt.close(fig)

fig, ax = plt.subplots(figsize=(8.5, 4.8), dpi=300)
rev_sorted = channel_summary.sort_values("realized_usd", ascending=True)
y_pos = np.arange(len(rev_sorted))
height = 0.36
b1 = ax.barh(y_pos + height / 2, rev_sorted["quoted_usd"], height, label="Quoted Value ($)", color=SLATE)
b2 = ax.barh(y_pos - height / 2, rev_sorted["realized_usd"], height, label="Realized Revenue ($)", color=GOLD)
ax.set_yticks(y_pos)
ax.set_yticklabels(rev_sorted.index)
ax.set_xlabel("USD ($)")
ax.set_title("Quoted Pipeline vs. Realized Revenue by Source Channel")
ax.legend(loc="lower right", frameon=True, facecolor="#111111", edgecolor="#3A3324")
ax.grid(axis="x", linestyle="--", alpha=0.2, color=CREAM)
max_val = rev_sorted["quoted_usd"].max()
ax.set_xlim(0, max_val * 1.18)
for bar in b2:
    w = bar.get_width()
    ax.text(w + max_val * 0.015, bar.get_y() + bar.get_height() / 2, f"${w:,.0f}", va="center", fontsize=8.5, color=GOLD)
fig.tight_layout()
fig.savefig(os.path.join(CHARTS_DIR, "02_revenue_by_channel.png"))
plt.close(fig)

fig, ax = plt.subplots(figsize=(8.2, 4.6), dpi=300)
resp_plot = response_summary.reset_index()
x_pos = np.arange(len(resp_plot))
bars3 = ax.bar(x_pos, resp_plot["conversion_rate"] * 100, color=MUTED_GOLD, width=0.52)
if len(bars3) > 0:
    bars3[0].set_color(GOLD)
ax.set_xticks(x_pos)
ax.set_xticklabels(resp_plot["response_bucket"].astype(str))
ax.set_ylim(0, 115)
ax.set_ylabel("Booking Conversion Rate (%)")
ax.set_xlabel("First Response Time Window")
ax.set_title(f"Faster Follow-Up Drives Higher Conversion (Mann-Whitney p = {p_mw:.2e})")
ax.grid(axis="y", linestyle="--", alpha=0.2, color=CREAM)
for bar, (_, row) in zip(bars3, resp_plot.iterrows()):
    pct = row["conversion_rate"] * 100
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        pct + 2.5,
        f"{pct:.1f}%\n(n={int(row['inquiries'])})",
        ha="center",
        va="bottom",
        fontsize=8.5,
        color=CREAM,
    )
fig.tight_layout()
fig.savefig(os.path.join(CHARTS_DIR, "03_conversion_by_response_time.png"))
plt.close(fig)

fig, ax = plt.subplots(figsize=(8.2, 4.6), dpi=300)
data_groups = [resp_booked, resp_not_booked]
bp = ax.boxplot(
    data_groups,
    tick_labels=["Booked", "Not Booked"],
    patch_artist=True,
    widths=0.42,
    medianprops=dict(color="#111111", linewidth=2),
    whiskerprops=dict(color=CREAM, linewidth=1.2),
    capprops=dict(color=CREAM, linewidth=1.2),
    flierprops=dict(marker="o", markerfacecolor=GOLD, markeredgecolor=CREAM, markersize=5, alpha=0.85),
)
colors_box = [GOLD, SLATE]
for patch, col in zip(bp["boxes"], colors_box):
    patch.set_facecolor(col)
    patch.set_alpha(0.9)
ax.set_ylabel("First Response Time (Hours)")
ax.set_title("Response Delay Distribution: Booked vs. Non-Booked Leads")
ax.grid(axis="y", linestyle="--", alpha=0.2, color=CREAM)
fig.tight_layout()
fig.savefig(os.path.join(CHARTS_DIR, "04_response_time_boxplot.png"))
plt.close(fig)

print(f"\nCharts saved to: {CHARTS_DIR}")