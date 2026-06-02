from paths import TRAINING_DIR, FINAL_DIR, INPUT_DIR

import numpy as np
from sklearn.linear_model import SGDClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
import pandas as pd
from sklearn.metrics import accuracy_score, precision_score, f1_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.ensemble import AdaBoostClassifier
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import plot_tree
from sklearn.metrics import classification_report
from sklearn.metrics import confusion_matrix
from sklearn.metrics import det_curve
import matplotlib.pyplot as plt
from sklearn.ensemble import StackingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import ConfusionMatrixDisplay
from sklearn.svm import SVC
from sklearn import metrics
from sklearn.metrics import DetCurveDisplay
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import PredictionErrorDisplay


AFIB_df = pd.read_csv(TRAINING_DIR / "bradycardia_data.csv")
AFIB_test = AFIB_df.sample(frac=0.2, random_state=42)  # random_state for reproducibility
AFIB_X = AFIB_df.drop(AFIB_test.index)

Sinus_df = pd.read_csv(TRAINING_DIR / "sinus_data3.csv")
Sinus_test = Sinus_df.sample(frac=0.2, random_state=42)  # random_state for reproducibility
Sinus_X = Sinus_df.drop(Sinus_test.index)


tachycardia_df = pd.read_csv(TRAINING_DIR / "tachycardia_data.csv")
tachycardia_test = tachycardia_df.sample(frac=0.2, random_state=42)  # random_state for reproducibility
tachycardia_X = tachycardia_df.drop(tachycardia_test.index)


bradycardia_df = pd.read_csv(TRAINING_DIR / "bradycardia_data.csv")
bradycardia_test = bradycardia_df.sample(frac=0.2, random_state=42)  # random_state for reproducibility
bradycardia_X = bradycardia_df.drop(bradycardia_test.index)

X = pd.concat([AFIB_X, Sinus_X, tachycardia_X, bradycardia_X], ignore_index=True)

test_X = pd.concat([Sinus_test, AFIB_test, tachycardia_test, bradycardia_test], ignore_index=True)
test_y = test_X['label']
test_X = test_X.drop(columns=['label'])


Y = X[['label']]

X = X.drop(columns=['label'])


Y_real = Y.to_numpy()
X_real = X.to_numpy()


clf = RandomForestClassifier(
    n_estimators=10,  # Increase the number of trees
    max_depth=20,       # Limit depth to prevent overfitting
    min_samples_split=5,  # Prevent too-small splits
    min_samples_leaf=2,   # Prevent too-small leaf nodes
    max_features='sqrt',  # Randomly selcect a subset of features
    random_state=42,
    class_weight='balanced'  # Handle class imbalance if present
)


clf.fit(X, Y)


y_pred = clf.predict(FINAL_DIR / "MLINPUT.csv")

print(y_pred)

print(accuracy_score(test_y, y_pred))
print("f1", f1_score(test_y, y_pred, average='macro'))
print("precision", precision_score(test_y, y_pred, average='macro'))
cm = confusion_matrix(test_y, y_pred)
print(cm)
fpr, fnr = {}, {}
for i in range(len(cm)):
    FP = sum(cm[:, i]) - cm[i, i]  # False Positives for class i
    FN = sum(cm[i, :]) - cm[i, i]  # False Negatives for class i
    TP = cm[i, i]  # True Positives
    TN = np.sum(cm) - (FP + FN + TP)  # True Negatives

    fpr[i] = 100 * (FP / (FP + TN) if (FP + TN) > 0 else 0)
    fnr[i] = 100 * (FN / (FN + TP) if (FN + TP) > 0 else 0)

print("FPR:", fpr)
print("FNR:", fnr)

disp = ConfusionMatrixDisplay(confusion_matrix=cm,
                              display_labels=clf.classes_)

disp.plot()

import matplotlib.pyplot as plt
import pandas as pd

# Plot feature importances
feature_importances = clf.feature_importances_
features = X.columns  # Assuming X is a DataFrame with feature names

# Create a DataFrame with feature names and their importance scores
feature_df = pd.DataFrame({'Feature': features, 'Importance': feature_importances})
feature_df = feature_df.sort_values(by='Importance', ascending=False)


# Plot
plt.figure(figsize=(10, 6))
plt.barh(feature_df['Feature'], feature_df['Importance'])
plt.xlabel('Importance')
plt.title('Feature Importance')
plt.show()

# DET Curve for Error Visualization

from sklearn.metrics import matthews_corrcoef
print(matthews_corrcoef(test_y, y_pred))

plt.show()

individual_tree = clf.estimators_[0]  # Get the first tree (you can choose any index)

# Visualize the decision tree using Matplotlib's plot_tree method
plt.figure(figsize=(12, 8))
plot_tree(individual_tree, feature_names=X.columns, class_names=Y['label'].unique(), filled=True)
plt.savefig('tree.png')