from cv import *
P.update(learning_rate=0.08)
LAGS = BASE + ["TARGET_LAG1", "PRESENT_PREV"]
run(BASE, [0, 1], 3, "base")
run(BASE, [2], 3, "base")
run(BASE, [1, 2], 3, "base")
run(BASE, [0, 1, 2], 3, "base")
run(LAGS, [0, 1, 2], 3, "base+lag1")
run(LAGS, [1, 2], 3, "base+lag1")
# AUC de lag1 por si solo en agosto
va = df[df.M == 3]
print("AUC TARGET_LAG1 (fillna .2)", roc_auc_score(va.TARGET, va.TARGET_LAG1.fillna(0.2)))
