import pandas as pd
import matplotlib.pyplot as plt
import os

def parse_file(filepath):
    rows = []
    if not os.path.exists(filepath):
        print(f"WARNING: {filepath} not found")
        return pd.DataFrame()
    with open(filepath) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and not line.startswith("e7") and not line.startswith("9dd"):
                parts = line.split()
                if len(parts) >= 9:
                    try:
                        size = int(parts[0])
                        time = float(parts[5])
                        busbw = float(parts[7])
                        if size > 0:
                            rows.append({"size": size, "time_us": time, "busbw": busbw})
                    except:
                        continue
    return pd.DataFrame(rows)

b8 = r"C:\Users\micha\Downloads\cwSVnxNY\data\8x_a100_nvswitch\\"
figs = r"C:\Users\micha\Downloads\cwSVnxNY\figures\\"

size_ticks = [8, 512, 32768, 1048576, 33554432, 1073741824, 8589934592]
size_labels = ["8B", "512B", "32KB", "1MB", "32MB", "1GB", "8GB"]

def apply_xaxis(ax):
    ax.set_xticks(size_ticks)
    ax.set_xticklabels(size_labels, rotation=45, fontsize=9)
    ax.set_xlim(8, 8589934592)

# ── Plot A: Ring vs Tree vs Auto ─────────────────────────────────────────────
fig, (ax_main, ax_zoom) = plt.subplots(1, 2, figsize=(16, 6))

for fname, label, color, ls in [
    ("allreduce_ring_8g.txt", "Ring", "#1f77b4", "-"),
    ("allreduce_tree_8g.txt", "Tree", "#ff7f0e", "--"),
    ("allreduce_auto_8g.txt", "Auto", "#2ca02c", "-"),
]:
    df = parse_file(b8 + fname)
    if not df.empty:
        ax_main.semilogx(df["size"], df["busbw"], label=label, color=color,
                        linestyle=ls, marker="o", markersize=4, linewidth=2)
        # zoom panel — small messages only up to 1MB
        small = df[df["size"] <= 1048576]
        ax_zoom.semilogx(small["size"], small["busbw"], label=label, color=color,
                        linestyle=ls, marker="o", markersize=5, linewidth=2)

# Main plot annotations
ax_main.axvspan(4096, 8192, alpha=0.12, color="orange")
ax_main.axvline(x=4096,  color="orange", linestyle=":", alpha=0.7, linewidth=1.5)
ax_main.axvline(x=16384, color="orange", linestyle=":", alpha=0.7, linewidth=1.5)
ax_main.text(5500, 120, "Tree\nzone", fontsize=9, color="darkorange", ha="center")
apply_xaxis(ax_main)
ax_main.set_xlabel("Message Size", fontsize=12)
ax_main.set_ylabel("Bus Bandwidth (GB/s)", fontsize=12)
ax_main.set_title("Full range (8B – 8GB)", fontsize=12)
ax_main.legend(fontsize=11)
ax_main.grid(True, alpha=0.3)

# Zoom plot annotations
ax_zoom.axvspan(4096, 8192, alpha=0.15, color="orange", label="Tree advantage zone")
ax_zoom.axvline(x=4096,  color="orange", linestyle=":", alpha=0.7, linewidth=1.5)
ax_zoom.axvline(x=16384, color="orange", linestyle=":", alpha=0.7, linewidth=1.5)
ax_zoom.text(4096,  0.22, "4KB",  fontsize=8, color="darkorange", ha="center")
ax_zoom.text(16384, 0.22, "16KB", fontsize=8, color="darkorange", ha="center")
zoom_ticks = [8, 64, 512, 4096, 16384, 65536, 524288, 1048576]
zoom_labels = ["8B", "64B", "512B", "4KB", "16KB", "64KB", "512KB", "1MB"]
ax_zoom.set_xticks(zoom_ticks)
ax_zoom.set_xticklabels(zoom_labels, rotation=45, fontsize=8)
ax_zoom.set_xlim(8, 1048576)
ax_zoom.set_xlabel("Message Size", fontsize=12)
ax_zoom.set_ylabel("Bus Bandwidth (GB/s)", fontsize=12)
ax_zoom.set_title("Zoom: small messages (8B – 1MB)", fontsize=12)
ax_zoom.legend(fontsize=10)
ax_zoom.grid(True, alpha=0.3)

fig.suptitle("AllReduce: Ring vs Tree vs Auto — 8× A100 SXM4 80GB NVSwitch", fontsize=13, y=1.02)
plt.tight_layout()
plt.savefig(figs + "plotA_ring_tree_auto_8x.png", dpi=150, bbox_inches="tight")
plt.close()
print("Plot A done")

# ── Plot B: Protocol comparison ───────────────────────────────────────────────
fig, (ax_main, ax_zoom) = plt.subplots(1, 2, figsize=(16, 6))

for fname, label, color, ls in [
    ("allreduce_ll_8g.txt",    "LL",            "#d62728", "--"),
    ("allreduce_ll128_8g.txt", "LL128",          "#9467bd", "-."),
    ("allreduce_auto_8g.txt",  "Auto (default)", "#2ca02c", "-"),
]:
    df = parse_file(b8 + fname)
    if not df.empty:
        ax_main.semilogx(df["size"], df["busbw"], label=label, color=color,
                        linestyle=ls, marker="o", markersize=4, linewidth=2)
        small = df[df["size"] <= 1048576]
        ax_zoom.semilogx(small["size"], small["busbw"], label=label, color=color,
                        linestyle=ls, marker="o", markersize=5, linewidth=2)

# Main annotations
ax_main.axvline(x=16384, color="gray", linestyle=":", alpha=0.7, linewidth=1.5)
ax_main.axvline(x=32768, color="gray", linestyle=":", alpha=0.7, linewidth=1.5)
ax_main.text(16384, 180, "16KB\nLL128>LL", fontsize=8, color="gray", ha="center")
ax_main.text(32768, 180, "32KB\nAuto>LL128", fontsize=8, color="gray", ha="center")
ax_main.annotate("LL ceiling\n~90 GB/s", xy=(8589934592, 90.4),
                xytext=(1000000000, 110), fontsize=9, color="#d62728",
                arrowprops=dict(arrowstyle="->", color="#d62728"))
apply_xaxis(ax_main)
ax_main.set_xlabel("Message Size", fontsize=12)
ax_main.set_ylabel("Bus Bandwidth (GB/s)", fontsize=12)
ax_main.set_title("Full range (8B – 8GB)", fontsize=12)
ax_main.legend(fontsize=11)
ax_main.grid(True, alpha=0.3)

# Zoom annotations
ax_zoom.axvline(x=16384, color="gray", linestyle=":", alpha=0.7, linewidth=1.5)
ax_zoom.axvline(x=32768, color="gray", linestyle=":", alpha=0.7, linewidth=1.5)
ax_zoom.text(16384, 0.002, "16KB", fontsize=8, color="gray", ha="center", rotation=90)
ax_zoom.text(32768, 0.002, "32KB", fontsize=8, color="gray", ha="center", rotation=90)
zoom_ticks = [8, 64, 512, 4096, 16384, 32768, 131072, 524288, 1048576]
zoom_labels = ["8B", "64B", "512B", "4KB", "16KB", "32KB", "128KB", "512KB", "1MB"]
ax_zoom.set_xticks(zoom_ticks)
ax_zoom.set_xticklabels(zoom_labels, rotation=45, fontsize=8)
ax_zoom.set_xlim(8, 1048576)
ax_zoom.set_xlabel("Message Size", fontsize=12)
ax_zoom.set_ylabel("Bus Bandwidth (GB/s)", fontsize=12)
ax_zoom.set_title("Zoom: small messages (8B – 1MB)", fontsize=12)
ax_zoom.legend(fontsize=10)
ax_zoom.grid(True, alpha=0.3)

fig.suptitle("AllReduce Protocol Comparison: LL vs LL128 vs Auto — 8× A100 SXM4 80GB NVSwitch", fontsize=13, y=1.02)
plt.tight_layout()
plt.savefig(figs + "plotB_protocols_8x.png", dpi=150, bbox_inches="tight")
plt.close()
print("Plot B done")

# ── Plot C: Collective comparison ─────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 6))
for fname, label, color in [
    ("allreduce_auto_8g.txt",    "AllReduce",    "#1f77b4"),
    ("allgather_auto_8g.txt",    "AllGather",    "#ff7f0e"),
    ("reducescatter_auto_8g.txt","ReduceScatter","#2ca02c"),
]:
    df = parse_file(b8 + fname)
    if not df.empty:
        ax.semilogx(df["size"], df["busbw"], label=label, color=color,
                   marker="o", markersize=4, linewidth=2)

ax.axvline(x=33554432, color="red", linestyle=":", alpha=0.6, linewidth=1.5)
ax.text(33554432, 15, "AllGather\ndip 32MB", fontsize=9, color="red", ha="center")
apply_xaxis(ax)
ax.set_xlabel("Message Size", fontsize=12)
ax.set_ylabel("Bus Bandwidth (GB/s)", fontsize=12)
ax.set_title("Collective Comparison: AllReduce vs AllGather vs ReduceScatter\n8× A100 SXM4 80GB — NVSwitch", fontsize=13)
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(figs + "plotC_collectives_8x.png", dpi=150, bbox_inches="tight")
plt.close()
print("Plot C done")

# ── Plot D1: Algorithm peak bandwidth summary ─────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
algo_labels = ["Ring", "Tree", "Auto"]
algo_files  = ["allreduce_ring_8g.txt", "allreduce_tree_8g.txt", "allreduce_auto_8g.txt"]
algo_colors = ["#1f77b4", "#ff7f0e", "#2ca02c"]
algo_peaks  = []
for fname in algo_files:
    df = parse_file(b8 + fname)
    algo_peaks.append(round(df["busbw"].max(), 1) if not df.empty else 0)

bars = ax.bar(algo_labels, algo_peaks, color=algo_colors, width=0.5)
ax.bar_label(bars, fmt="%.1f GB/s", padding=3, fontsize=11)
ax.set_ylabel("Peak Bus Bandwidth (GB/s)", fontsize=12)
ax.set_title("Peak AllReduce Bandwidth by Algorithm\n8× A100 SXM4 80GB — NVSwitch", fontsize=13)
ax.set_ylim(0, 260)
ax.grid(True, alpha=0.3, axis="y")
plt.tight_layout()
plt.savefig(figs + "plotD1_algorithm_peaks_8x.png", dpi=150, bbox_inches="tight")
plt.close()
print("Plot D1 done")

# ── Plot D2: Protocol peak bandwidth summary ──────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
proto_labels = ["LL", "LL128", "Auto"]
proto_files  = ["allreduce_ll_8g.txt", "allreduce_ll128_8g.txt", "allreduce_auto_8g.txt"]
proto_colors = ["#d62728", "#9467bd", "#2ca02c"]
proto_peaks  = []
for fname in proto_files:
    df = parse_file(b8 + fname)
    proto_peaks.append(round(df["busbw"].max(), 1) if not df.empty else 0)

bars = ax.bar(proto_labels, proto_peaks, color=proto_colors, width=0.5)
ax.bar_label(bars, fmt="%.1f GB/s", padding=3, fontsize=11)
ax.set_ylabel("Peak Bus Bandwidth (GB/s)", fontsize=12)
ax.set_title("Peak AllReduce Bandwidth by Protocol\n8× A100 SXM4 80GB — NVSwitch", fontsize=13)
ax.set_ylim(0, 260)
ax.grid(True, alpha=0.3, axis="y")

# Add percentage loss annotations
for i, (label, peak) in enumerate(zip(proto_labels, proto_peaks)):
    if label != "Auto":
        loss = round((1 - peak / proto_peaks[2]) * 100, 1)
        ax.text(i, peak + 8, f"−{loss}% vs Auto", ha="center", fontsize=9, color="gray")

plt.tight_layout()
plt.savefig(figs + "plotD2_protocol_peaks_8x.png", dpi=150, bbox_inches="tight")
plt.close()
print("Plot D2 done")

print("\nAll plots saved to figures/")
print("\nSummary:")
print(f"  Algorithm peaks — Ring: {algo_peaks[0]}, Tree: {algo_peaks[1]}, Auto: {algo_peaks[2]}")
print(f"  Protocol peaks  — LL: {proto_peaks[0]}, LL128: {proto_peaks[1]}, Auto: {proto_peaks[2]}")