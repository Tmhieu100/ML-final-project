from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

# Cấu hình đường dẫn theo cấu trúc dự án
RAW_DATA_PATH = Path("./src/datasets/results.csv")
OUTPUT_DIR = Path("./reports/salary_outlier")
SALARY_COL = "ConvertedCompYearly"


def load_raw_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Không tìm thấy file dữ liệu gốc tại: {path}")
    return pd.read_csv(path, low_memory=False)


def filter_target_developers(df: pd.DataFrame) -> pd.DataFrame:
    filtered = df.copy()

    if "MainBranch" in filtered.columns:
        filtered = filtered[filtered["MainBranch"] == "I am a developer by profession"]

    if "Employment" in filtered.columns:
        mask_employed = (
            filtered["Employment"]
            .astype(str)
            .str.contains("Employed", case=False, na=False)
        )
        filtered = filtered[mask_employed]

    if "OrgSize" in filtered.columns:
        mask_not_freelance = ~filtered["OrgSize"].astype(str).str.contains(
            "freelancer|just me|sole proprietor", case=False, na=False
        )
        filtered = filtered[mask_not_freelance]

    if "DevType" in filtered.columns:
        mask_not_student = ~filtered["DevType"].astype(str).str.contains(
            "student", case=False, na=False
        )
        filtered = filtered[mask_not_student]

    filtered[SALARY_COL] = pd.to_numeric(filtered[SALARY_COL], errors="coerce")
    filtered = filtered.dropna(subset=[SALARY_COL]).copy()
    return filtered


def compute_outlier_thresholds(salary: pd.Series) -> dict:
    q1 = float(salary.quantile(0.25))
    q3 = float(salary.quantile(0.75))
    iqr = q3 - q1
    iqr_lower = q1 - 1.5 * iqr
    iqr_upper = q3 + 1.5 * iqr

    p01 = float(salary.quantile(0.01))
    p99 = float(salary.quantile(0.99))

    iqr_outliers = (salary < iqr_lower) | (salary > iqr_upper)
    pct_outliers = (salary < p01) | (salary > p99)

    return {
        "count": int(salary.count()),
        "mean": float(salary.mean()),
        "median": float(salary.median()),
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "iqr_lower": iqr_lower,
        "iqr_upper": iqr_upper,
        "iqr_outlier_count": int(iqr_outliers.sum()),
        "iqr_outlier_pct": float(iqr_outliers.mean() * 100),
        "p01": p01,
        "p99": p99,
        "pct_outlier_count": int(pct_outliers.sum()),
        "pct_outlier_pct": float(pct_outliers.mean() * 100),
    }


def plot_salary_outliers(salary: pd.Series, stats: dict, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    # 1. Boxplot & Violin/Strip so sánh ngưỡng IQR và 1%-99% (thang log10 để dễ quan sát)
    positive_salary = salary[salary > 0]
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))

    sns.boxplot(x=positive_salary, ax=axes[0], color="#7fb3d5")
    axes[0].set_xscale("log")
    if stats["iqr_lower"] > 0:
        axes[0].axvline(
            stats["iqr_lower"],
            color="#c0392b",
            linestyle="--",
            linewidth=1.5,
            label=f"IQR Lower: ${stats['iqr_lower']:,.0f}",
        )
    axes[0].axvline(
        stats["iqr_upper"],
        color="#c0392b",
        linestyle="--",
        linewidth=1.5,
        label=f"IQR Upper: ${stats['iqr_upper']:,.0f}",
    )
    axes[0].axvline(
        stats["p01"],
        color="#27ae60",
        linestyle="-.",
        linewidth=1.5,
        label=f"P1: ${stats['p01']:,.0f}",
    )
    axes[0].axvline(
        stats["p99"],
        color="#27ae60",
        linestyle="-.",
        linewidth=1.5,
        label=f"P99: ${stats['p99']:,.0f}",
    )
    axes[0].set_title("Boxplot Lương (Log Scale) & Ngưỡng IQR / 1%-99%")
    axes[0].set_xlabel(f"{SALARY_COL} (USD/năm, log scale)")
    axes[0].legend(loc="upper left", fontsize=9)

    # 2. Histogram & KDE trong vùng phân vị 1% - 99%
    trimmed_98 = salary[(salary >= stats["p01"]) & (salary <= stats["p99"])]
    sns.histplot(trimmed_98, bins=50, kde=True, ax=axes[1], color="#2980b9", alpha=0.65)
    axes[1].axvline(
        stats["median"],
        color="#111111",
        linestyle="-",
        linewidth=1.5,
        label=f"Median: ${stats['median']:,.0f}",
    )
    if stats["iqr_upper"] <= stats["p99"]:
        axes[1].axvline(
            stats["iqr_upper"],
            color="#c0392b",
            linestyle="--",
            linewidth=1.5,
            label=f"IQR Upper: ${stats['iqr_upper']:,.0f}",
        )
    axes[1].axvline(
        stats["p99"],
        color="#27ae60",
        linestyle="-.",
        linewidth=1.5,
        label=f"P99: ${stats['p99']:,.0f}",
    )
    axes[1].set_title("Phân phối Lương trong khoảng 1% - 99%")
    axes[1].set_xlabel(f"{SALARY_COL} (USD/năm)")
    axes[1].set_ylabel("Số lượng mẫu")
    axes[1].legend(loc="upper right", fontsize=9)

    plt.tight_layout()
    plt.savefig(output_dir / "salary_outlier_thresholds.png", dpi=200)
    plt.close()

    # 3. Biểu đồ so sánh tỷ lệ outlier của từng phương pháp
    fig, ax = plt.subplots(figsize=(7, 5))
    methods = ["IQR (1.5×IQR)", "Percentile (1% - 99%)"]
    counts = [stats["iqr_outlier_count"], stats["pct_outlier_count"]]
    pcts = [stats["iqr_outlier_pct"], stats["pct_outlier_pct"]]

    bars = ax.bar(methods, counts, color=["#e67e22", "#16a085"], width=0.5)
    for bar, cnt, pct in zip(bars, counts, pcts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{cnt:,} ({pct:.2f}%)",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )
    ax.set_title("Số lượng & Tỷ lệ Outlier theo từng phương pháp")
    ax.set_ylabel("Số dòng ngoại lai")
    plt.tight_layout()
    plt.savefig(output_dir / "salary_outlier_counts.png", dpi=200)
    plt.close()


def main() -> None:
    raw_df = load_raw_data(RAW_DATA_PATH)
    filtered_df = filter_target_developers(raw_df)
    stats = compute_outlier_thresholds(filtered_df[SALARY_COL])

    print(f"Tổng dòng dữ liệu gốc: {len(raw_df):,}")
    print(f"Số dòng sau lọc đối tượng hợp lệ: {len(filtered_df):,}")
    print(
        f"IQR: Q1=${stats['q1']:,.0f}, Q3=${stats['q3']:,.0f}, "
        f"Lower=${stats['iqr_lower']:,.0f}, Upper=${stats['iqr_upper']:,.0f}, "
        f"Outliers={stats['iqr_outlier_count']:,} ({stats['iqr_outlier_pct']:.2f}%)"
    )
    print(
        f"1%-99%: P1=${stats['p01']:,.0f}, P99=${stats['p99']:,.0f}, "
        f"Outliers={stats['pct_outlier_count']:,} ({stats['pct_outlier_pct']:.2f}%)"
    )

    plot_salary_outliers(filtered_df[SALARY_COL], stats, OUTPUT_DIR)
    print(f"Đã lưu biểu đồ vào: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
