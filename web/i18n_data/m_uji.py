"""Terjemahan Inggris kalkulator uji statistik (registry_uji.py): metadata metode dan label isian."""
from . import METHODS_EN as M
from .fields import FIELDS_EN, HELP_EN

# slug: (title, desc, tags, when, assume, read)
M["uji-t-satu-sampel"] = (
    "One-Sample t Test", "Test whether the mean of one group differs from a reference value, such as a pass mark, a target, or a quality standard.",
    ["One-sample t test", "Reference value", "Cohen's d"],
    "Use it when you have one group of numeric data and want to compare its mean with a single reference number, such as a pass mark of 75, a production target, or a standard pack weight.",
    "Numeric (interval/ratio) data, independent observations, and a normal distribution. With n ≥ 30 the t test is fairly robust to mild non-normality.",
    "Compare Sig. with α (or |t| with the critical t). Sig. < α means the mean differs significantly from the reference value. A confidence interval for the mean difference that excludes 0 leads to the same conclusion.")
M["uji-t-sampel-independen"] = (
    "Independent Samples t Test", "Compare the means of two separate groups (for example an experimental and a control class), with Levene's test, the Welch version, and Cohen's d.",
    ["Independent t test", "Levene's test", "Welch", "Cohen's d"],
    "Use it to compare the means of two groups with different members, such as experimental vs control classes, men vs women, or two product brands.",
    "Numeric data, two independent groups, each normally distributed. Variances may differ: if Levene's test is significant, read the Welch row (equal variances not assumed).",
    "Read Levene's test first to pick the result row. In that row, Sig. < α means the two group means differ significantly. Cohen's d shows how large the difference is.")
M["uji-t-berpasangan"] = (
    "Paired Samples t Test", "Compare two measurements on the same subjects, such as pretest and posttest scores, or before and after a treatment.",
    ["Paired t test", "Pretest–posttest", "Cohen's dz"],
    "Use it when every subject is measured twice (before–after, pretest–posttest, left–right), so the two sets of data are paired.",
    "Complete pairs, pairs independent of each other, and normally distributed paired differences.",
    "Differences are computed as Measurement 2 − Measurement 1. Sig. < α means there is a significant change; the sign of the mean difference shows its direction (positive = increase).")
M["uji-mann-whitney"] = (
    "Mann-Whitney U Test", "The nonparametric alternative to the independent t test for comparing two groups when the data are not normal or are ordinal.",
    ["Nonparametric", "Mann-Whitney U", "Ranks"],
    "Use it to compare two independent groups when the data are not normally distributed, the samples are small, or the data are ordinal scores (for example a Likert scale).",
    "The two groups are independent and the variable is at least ordinal. To interpret the result as a difference in medians, the two distributions should have a similar shape.",
    "Sig. < α means the two groups differ significantly. The group with the higher mean rank tends to have larger values. Exact Sig. is used for small samples without ties.")
M["korelasi-pearson-spearman"] = (
    "Pearson, Spearman, and Kendall Correlation", "Measure the strength and direction of relationships between numeric variables, with critical r, significance tests, a correlation matrix, and scatter plots.",
    ["Pearson", "Spearman", "Kendall", "Critical r"],
    "Use it to see whether two variables move together, for example motivation and learning achievement, before or alongside a regression analysis.",
    "Pearson: both variables numeric, a linear relationship, and (for the significance test) normal distributions. Spearman and Kendall only need ordinal data and a monotonic relationship.",
    "The sign of the coefficient shows the direction (positive = same direction). Its size shows the strength: 0.8–1 very strong, 0.6–0.8 strong, 0.4–0.6 moderate. Sig. < α (or r > critical r) means the correlation is significant.")
M["uji-chi-square"] = (
    "Chi-Square Test of Independence", "Test the association between two categorical variables with a crosstab, expected counts, Yates' correction, Fisher's exact test, and Cramér's V.",
    ["Crosstab", "Fisher's exact", "Cramér's V"],
    "Use it when both variables are categories, such as gender and purchase intention, education level and product choice, or treatment and recovery status.",
    "Independent observations, each respondent in exactly one cell, and no more than 20% of cells with an expected count below 5 (none below 1). For a small 2×2 table, use Fisher's exact test.",
    "Sig. < α (or χ² > critical χ²) means the two variables are associated. Cramér's V shows the strength of the association; row percentages show its pattern.")
M["uji-normalitas"] = (
    "Normality Test (Shapiro-Wilk & Kolmogorov-Smirnov)", "Check whether data are normally distributed with Shapiro-Wilk and Kolmogorov-Smirnov (Lilliefors correction), plus skewness, kurtosis, Q-Q plots, and histograms.",
    ["Shapiro-Wilk", "Kolmogorov-Smirnov", "Lilliefors", "Q-Q plot"],
    "Use it as an assumption check before a t test, ANOVA, Pearson correlation, or regression. For regression, normality is usually tested on the residuals.",
    "Independent observations and at least 5 values per variable. In very large samples normality tests flag tiny deviations, so look at the Q-Q plot as well.",
    "Sig. ≥ α means the data are considered normal. Shapiro-Wilk is usually reported for n ≤ 50 and Kolmogorov-Smirnov for n > 50. Points on the Q-Q plot that follow the line indicate normality.")
M["uji-validitas-reliabilitas"] = (
    "Questionnaire Validity and Reliability (Cronbach's Alpha)", "Item validity (item r vs critical r, item-total correlation) and Cronbach's alpha reliability for questionnaires or Likert scales.",
    ["Validity", "Reliability", "Cronbach's alpha", "Likert"],
    "Use it when piloting a questionnaire: validity checks that each item measures the same construct, reliability checks that answers are consistent. Test each variable (construct) separately.",
    "One row = one respondent, one column = one numeric item score (e.g. Likert 1–5). Reverse-score negatively worded items first. Pilots usually have at least 30 respondents.",
    "An item is valid when its r > critical r (or Sig. < α). The instrument is reliable when Cronbach's alpha ≥ the threshold (0.6 or 0.7). The “alpha if item deleted” column shows items that weaken reliability.")
M["kalkulator-ukuran-sampel"] = (
    "Sample Size Calculator (Slovin, Lemeshow, Power)", "Find the minimum sample size with the Slovin, Lemeshow, Cochran, and Krejcie-Morgan formulas, plus power analysis for t tests and correlation.",
    ["Slovin formula", "Lemeshow", "Krejcie-Morgan", "Power analysis"],
    "Use it while writing a proposal to decide how many respondents or subjects to collect. Surveys use Slovin/Lemeshow; experiments and comparison tests use power analysis.",
    "The sample is drawn at random from the population. The proportion formulas assume simple random sampling; p = 0.5 gives the safest result when the proportion is unknown.",
    "Take n from the row that matches your research design, round it up, and add a 10–20% buffer for incomplete data.")

FIELDS_EN.update({
    "Variabel yang diuji (numerik)": "Variable to test (numeric)", "Nilai acuan (μ₀), mis. KKM atau target": "Reference value (μ₀), e.g. pass mark or target",
    "Hipotesis alternatif (H₁)": "Alternative hypothesis (H₁)", "Kolom kelompok (tepat 2 kategori)": "Group column (exactly 2 categories)",
    "Pengukuran 1 (mis. pretest / sebelum)": "Measurement 1 (e.g. pretest / before)", "Pengukuran 2 (mis. posttest / sesudah)": "Measurement 2 (e.g. posttest / after)",
    "Variabel respon (numerik/ordinal)": "Response variable (numeric/ordinal)", "Variabel (minimal 2)": "Variables (at least 2)", "Metode korelasi": "Correlation method",
    "Variabel baris (kategorik)": "Row variable (categorical)", "Variabel kolom (kategorik)": "Column variable (categorical)",
    "Kolom frekuensi (opsional, bila data sudah berupa tabel ringkas)": "Frequency column (optional, if the data are already a summary table)",
    "Uji per kelompok (opsional)": "Test by group (optional)", "Butir pertanyaan (item)": "Questionnaire items",
    "Batas reliabel Cronbach's alpha": "Cronbach's alpha reliability threshold", "Jumlah populasi N (isi 0 bila tidak diketahui)": "Population size N (0 if unknown)",
    "Batas galat / margin of error (e)": "Margin of error (e)", "Perkiraan proporsi populasi (p)": "Expected population proportion (p)",
    "Ukuran efek Cohen's d (untuk uji t)": "Effect size Cohen's d (for t tests)", "Power (1 − β)": "Power (1 − β)", "Korelasi yang diharapkan (r)": "Expected correlation (r)",
})
HELP_EN.update({
    "Kelompok 1 = kategori yang muncul pertama pada data.": "Group 1 = the category that appears first in the data.",
    "Pearson: data numerik normal, hubungan linear. Spearman/Kendall: data ordinal atau tidak normal.":
        "Pearson: normal numeric data, linear relationship. Spearman/Kendall: ordinal or non-normal data.",
})
