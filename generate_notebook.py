import json

notebook = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# AI-Based Student Performance Prediction System\n",
    "## 12. Machine Learning Project\n",
    "\n",
    "**Objective:** Develop a machine learning model capable of predicting student performance based on academic and behavioral data."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "import pandas as pd\n",
    "import numpy as np\n",
    "import matplotlib.pyplot as plt\n",
    "import seaborn as sns\n",
    "from sklearn.model_selection import train_test_split\n",
    "from sklearn.preprocessing import StandardScaler\n",
    "from sklearn.linear_model import LinearRegression\n",
    "from sklearn.tree import DecisionTreeClassifier\n",
    "from sklearn.ensemble import RandomForestClassifier\n",
    "from sklearn.svm import SVC\n",
    "from sklearn.metrics import mean_squared_error, r2_score, accuracy_score, classification_report\n",
    "import warnings\n",
    "warnings.filterwarnings('ignore')\n",
    "\n",
    "# Set plot style\n",
    "sns.set_theme(style='whitegrid')\n",
    "plt.rcParams['figure.figsize'] = (10, 6)"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 1. Data Collection\n",
    "We will load our student performance dataset, containing features such as age, gender, study time, attendance, assignments completed, previous grades, and participation."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Load dataset\n",
    "df = pd.read_csv('student_performance_data.csv')\n",
    "display(df.head())\n",
    "print(f'Dataset Shape: {df.shape}')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 2. Exploratory Data Analysis (EDA) & Visualization\n",
    "Let's understand the distributions and correlations using **Matplotlib** and **Seaborn**."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Distribution of Final Grades\n",
    "sns.histplot(df['final_grade'], bins=30, kde=True, color='purple')\n",
    "plt.title('Distribution of Final Grades')\n",
    "plt.xlabel('Final Grade')\n",
    "plt.ylabel('Count')\n",
    "plt.show()\n",
    "\n",
    "# Attendance vs Final Grade\n",
    "sns.scatterplot(x='attendance', y='final_grade', hue='performance', data=df, palette='coolwarm')\n",
    "plt.title('Attendance vs Final Grade')\n",
    "plt.show()\n",
    "\n",
    "# Study Time vs Performance\n",
    "sns.boxplot(x='performance', y='study_time', data=df, palette='Set2')\n",
    "plt.title('Study Time impact on Performance (0 = Fail, 1 = Pass)')\n",
    "plt.show()\n",
    "\n",
    "# Correlation Heatmap\n",
    "corr = df.corr()\n",
    "plt.figure(figsize=(10, 8))\n",
    "sns.heatmap(corr, annot=True, cmap='viridis', fmt='.2f')\n",
    "plt.title('Feature Correlation Heatmap')\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 3. Data Preprocessing & Feature Selection\n",
    "We split the data and apply state-of-the-art normalization."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "X = df.drop(['final_grade', 'performance'], axis=1)\n",
    "y_reg = df['final_grade']\n",
    "y_clf = df['performance']\n",
    "\n",
    "X_train_r, X_test_r, y_train_r, y_test_r = train_test_split(X, y_reg, test_size=0.2, random_state=42)\n",
    "X_train_c, X_test_c, y_train_c, y_test_c = train_test_split(X, y_clf, test_size=0.2, random_state=42)\n",
    "\n",
    "scaler = StandardScaler()\n",
    "X_train_scaled_c = scaler.fit_transform(X_train_c)\n",
    "X_test_scaled_c = scaler.transform(X_test_c)\n",
    "\n",
    "X_train_scaled_r = scaler.fit_transform(X_train_r)\n",
    "X_test_scaled_r = scaler.transform(X_test_r)\n",
    "\n",
    "print('Data successfully split and scaled.')"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 4. Model Building, Training & Evaluation\n",
    "We build Linear Regression for continuous, and Decision Tree, Random Forest, SVM for classification logic."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "print('--- Continuous Prediction: Linear Regression ---')\n",
    "lin_reg = LinearRegression()\n",
    "lin_reg.fit(X_train_scaled_r, y_train_r)\n",
    "y_pred_r = lin_reg.predict(X_test_scaled_r)\n",
    "print(f'Mean Squared Error: {mean_squared_error(y_test_r, y_pred_r):.4f}')\n",
    "print(f'R2 Score: {r2_score(y_test_r, y_pred_r):.4f}')\n",
    "\n",
    "print('\\n--- Categorical Prediction Models ---')\n",
    "models = {\n",
    "    'Decision Tree': DecisionTreeClassifier(random_state=42),\n",
    "    'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),\n",
    "    'SVM': SVC(kernel='linear', probability=True, random_state=42)\n",
    "}\n",
    "\n",
    "best_acc = 0\n",
    "best_model_name = ''\n",
    "\n",
    "for name, model in models.items():\n",
    "    model.fit(X_train_scaled_c, y_train_c)\n",
    "    y_pred_c = model.predict(X_test_scaled_c)\n",
    "    acc = accuracy_score(y_test_c, y_pred_c)\n",
    "    print(f'{name} Accuracy: {acc:.4f}')\n",
    "    if acc > best_acc:\n",
    "        best_acc = acc\n",
    "        best_model_name = name\n",
    "\n",
    "print(f'\\n🏆 Best Classification Model: {best_model_name} with Accuracy {best_acc:.4f}')"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "name": "python",
   "version": "3"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 4
}

with open("Student_Performance_Prediction.ipynb", "w", encoding="utf-8") as f:
    json.dump(notebook, f, indent=1)
