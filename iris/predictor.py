from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier


def predict_species(measurements, algorithm):
    iris_data = load_iris()

    algorithms = {
        "logistic_regression": make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=300),
        ),
        "knn": make_pipeline(
            StandardScaler(),
            KNeighborsClassifier(n_neighbors=5),
        ),
        "decision_tree": DecisionTreeClassifier(random_state=42),
    }

    model = algorithms[algorithm]
    model.fit(iris_data.data, iris_data.target)

    predicted_index = model.predict([measurements])[0]
    predicted_name = iris_data.target_names[predicted_index]

    return f"Iris-{predicted_name}"