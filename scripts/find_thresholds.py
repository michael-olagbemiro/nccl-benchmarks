import pandas as pd
import os

def parse_file(filepath, label):
    rows = []
    if not os.path.exists(filepath):
        print(f"WARNING: {filepath} not found")
        return pd.DataFrame()
    with open(filepath) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and not line.startswith("e7"):
                parts = line.split()
                if len(parts) >= 9:
                    try:
                        size = int(parts[0])
                        time = float(parts[5])
                        busbw = float(parts[7])
                        if size > 0:
                            rows.append({"size": size, "time_us": time, "busbw": busbw, "label": label})
                    except:
                        continue
    return pd.DataFrame(rows)

def human_readable(size):
    if size < 1024:
        return f"{size}B"
    elif size < 1024**2:
        return f"{size//1024}KB"
    elif size < 1024**3:
        return f"{size//1024**2}MB"
    else:
        return f"{size//1024**3}GB"

def find_crossover(df1, df2, label1, label2):
    merged = pd.merge(df1[["size","busbw"]], df2[["size","busbw"]], on="size", suffixes=("_1","_2"))
    crossover = None
    for _, row in merged.iterrows():
        if row["busbw_2"] > row["busbw_1"]:
            crossover = row["size"]
            break
    if crossover:
        print(f"  {label2} beats {label1} at: {human_readable(int(crossover))} ({int(crossover)} bytes)")
    else:
        print(f"  {label1} beats {label2} across all message sizes")

base2 = r"C:\Users\micha\Downloads\cwSVnxNY\data\2x_a100_nvlink\\"
base4 = r"C:\Users\micha\Downloads\cwSVnxNY\data\4x_a100_nvlink\\"
base8 = r"C:\Users\micha\Downloads\cwSVnxNY\data\8x_a100_nvswitch\\"

for base, gpus in [(base2,"2x"),(base4,"4x"),(base8,"8x")]:
    print("=" * 60)
    print(f"THRESHOLD ANALYSIS — {gpus} A100")
    print("=" * 60)

    if gpus == "2x":
        ring  = parse_file(base + "allreduce_ring_simple.txt", "Ring")
        tree  = parse_file(base + "allreduce_tree_simple.txt", "Tree")
        auto  = parse_file(base + "allreduce_auto.txt", "Auto")
        ll    = parse_file(base + "allreduce_ll.txt", "LL")
        ll128 = parse_file(base + "allreduce_ll128.txt", "LL128")
    elif gpus == "4x":
        ring  = parse_file(base + "allreduce_ring_4g.txt", "Ring")
        tree  = parse_file(base + "allreduce_tree_4g.txt", "Tree")
        auto  = parse_file(base + "allreduce_auto_4g.txt", "Auto")
        ll    = parse_file(base + "allreduce_ll_4g.txt", "LL")
        ll128 = parse_file(base + "allreduce_ll128_4g.txt", "LL128")
    else:
        ring  = parse_file(base + "allreduce_ring_8g.txt", "Ring")
        tree  = parse_file(base + "allreduce_tree_8g.txt", "Tree")
        auto  = parse_file(base + "allreduce_auto_8g.txt", "Auto")
        ll    = parse_file(base + "allreduce_ll_8g.txt", "LL")
        ll128 = parse_file(base + "allreduce_ll128_8g.txt", "LL128")

    print("\nAlgorithm crossovers:")
    find_crossover(tree, ring, "Tree", "Ring")
    find_crossover(ring, tree, "Ring", "Tree")

    print("\nProtocol crossovers:")
    find_crossover(ll, ll128, "LL", "LL128")
    find_crossover(ll128, auto, "LL128", "Auto")
    find_crossover(ll, auto, "LL", "Auto")

    print("\nPeak bandwidth:")
    for label, df in [("Ring",ring),("Tree",tree),("Auto",auto),("LL",ll),("LL128",ll128)]:
        if not df.empty:
            print(f"  {label:8s}: {df['busbw'].max():.2f} GB/s")

print("\n")
print("=" * 60)
print("SCALING ANALYSIS — 2x vs 4x vs 8x (Auto AllReduce)")
print("=" * 60)
auto2 = parse_file(base2 + "allreduce_auto.txt", "2x")
auto4 = parse_file(base4 + "allreduce_auto_4g.txt", "4x")
auto8 = parse_file(base8 + "allreduce_auto_8g.txt", "8x")

merged = auto2[["size","busbw"]].merge(auto4[["size","busbw"]], on="size", suffixes=("_2x","_4x"))
merged = merged.merge(auto8[["size","busbw"]], on="size")
merged = merged.rename(columns={"busbw":"busbw_8x"})

print(f"\n{'Size':10s} {'2x GB/s':>10s} {'4x GB/s':>10s} {'8x GB/s':>10s} {'4x/2x':>8s} {'8x/2x':>8s}")
print("-" * 55)
key_sizes = [8, 1024, 65536, 1048576, 134217728, 1073741824, 8589934592]
for _, row in merged[merged["size"].isin(key_sizes)].iterrows():
    scale4 = row["busbw_4x"] / row["busbw_2x"] if row["busbw_2x"] > 0 else 0
    scale8 = row["busbw_8x"] / row["busbw_2x"] if row["busbw_2x"] > 0 else 0
    print(f"{human_readable(int(row['size'])):10s} {row['busbw_2x']:>10.2f} {row['busbw_4x']:>10.2f} {row['busbw_8x']:>10.2f} {scale4:>8.1f}x {scale8:>8.1f}x")

print("\nRing-Tree crossover progression:")
for base, gpus, r_file, t_file in [
    (base2, "2x", "allreduce_ring_simple.txt", "allreduce_tree_simple.txt"),
    (base4, "4x", "allreduce_ring_4g.txt",     "allreduce_tree_4g.txt"),
    (base8, "8x", "allreduce_ring_8g.txt",      "allreduce_tree_8g.txt"),
]:
    ring = parse_file(base + r_file, "Ring")
    tree = parse_file(base + t_file, "Tree")
    merged_rt = pd.merge(ring[["size","busbw"]], tree[["size","busbw"]], on="size", suffixes=("_r","_t"))
    crossover = merged_rt[merged_rt["busbw_r"] > merged_rt["busbw_t"]]["size"].min()
    print(f"  {gpus}: Ring beats Tree from {human_readable(int(crossover))} onwards")