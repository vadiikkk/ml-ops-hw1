import streamlit as st
import pandas as pd
import requests
import json
import io
from typing import Dict, Any

API_BASE_URL = "http://ml-service:8000"


def make_request(method: str, endpoint: str, **kwargs):
    try:
        url = f"{API_BASE_URL}{endpoint}"
        if method == "GET":
            response = requests.get(url, timeout=10)
        elif method == "POST":
            response = requests.post(url, **kwargs, timeout=30)
        elif method == "DELETE":
            response = requests.delete(url, timeout=10)
        else:
            return None, "Неподдерживаемый метод"
        
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.RequestException as e:
        return None, str(e)


def datasets_tab():
    st.header("Управление датасетами")
    
    st.subheader("Список датасетов")
    datasets_data, error = make_request("GET", "/datasets")
    
    if error:
        st.error(f"Ошибка API: {error}")
    else:
        if datasets_data:
            df = pd.DataFrame(datasets_data)
            st.dataframe(df)
            
            if st.button("Обновить список"):
                st.rerun()
        else:
            st.info("Нет доступных датасетов")
    
    st.divider()
    
    st.subheader("Загрузить новый датасет")
    uploaded_file = st.file_uploader("Выберите CSV или JSON файл", type=['csv', 'json'])
    
    if uploaded_file is not None:
        dataset_name = st.text_input("Имя датасета", value=uploaded_file.name)
        
        if st.button("Загрузить"):
            try:
                files = {'file': (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                data = {'dataset_name': dataset_name}
                response = requests.post(
                    f"{API_BASE_URL}/datasets/upload",
                    files=files,
                    data=data,
                    timeout=30
                )
                response.raise_for_status()
                st.success("Датасет успешно загружен")
                st.rerun()
            except Exception as e:
                st.error(f"Ошибка загрузки: {e}")


def inference_tab():
    st.header("Инференс моделей")
    
    models_data, error = make_request("GET", "/models")
    
    if error:
        st.error(f"Ошибка: {error}")
        return
    
    if not models_data:
        st.info("Нет обученных моделей")
        return
    
    model_names = [m['name'] for m in models_data if m['is_trained']]
    
    if not model_names:
        st.info("Нет обученных моделей для инференса")
        return
    
    selected_model = st.selectbox("Выберите модель", model_names)
    
    st.subheader("Ввод данных")
    input_method = st.radio("Способ ввода", ["Ручной ввод", "Загрузка файла"])
    
    data = None
    
    if input_method == "Ручной ввод":
        num_features = st.number_input("Количество признаков", min_value=1, value=2)
        num_samples = st.number_input("Количество образцов", min_value=1, value=1)
        
        rows = []
        for i in range(num_samples):
            cols = st.columns(num_features)
            row = []
            for j, col in enumerate(cols):
                val = col.number_input(f"Признак {j+1}", key=f"sample_{i}_feature_{j}")
                row.append(val)
            rows.append(row)
        
        if rows and all(row for row in rows):
            data = rows
    
    else:
        uploaded_file = st.file_uploader("Загрузите CSV файл с данными", type=['csv'])
        if uploaded_file is not None:
            df = pd.read_csv(uploaded_file)
            st.dataframe(df)
            data = df.values.tolist()
    
    if data and st.button("Получить предсказания"):
        try:
            payload = {
                "model_name": selected_model,
                "data": data
            }
            response_data, error = make_request("POST", "/models/predict", json=payload)
            
            if error:
                st.error(f"Ошибка: {error}")
            else:
                st.subheader("Результаты предсказаний")
                predictions = response_data['predictions']
                st.write(predictions)
                
                if len(predictions) == len(data):
                    result_df = pd.DataFrame({
                        'Образец': range(1, len(predictions) + 1),
                        'Предсказание': predictions
                    })
                    st.dataframe(result_df)
        except Exception as e:
            st.error(f"Ошибка: {e}")


def training_tab():
    st.header("Обучение моделей")
    
    available_models, error = make_request("GET", "/models/available")
    
    if error:
        st.error(f"Ошибка: {error}")
        return
    
    if not available_models:
        st.info("Нет доступных типов моделей")
        return
    
    model_type = st.selectbox("Тип модели", available_models)
    model_name = st.text_input("Имя модели", value=f"{model_type}_model_1")
    
    st.subheader("Гиперпараметры (JSON)")
    default_params = {
        "linear": {"C": 1.0, "max_iter": 1000, "solver": "lbfgs"},
        "tree": {"n_estimators": 100, "max_depth": 10, "min_samples_split": 2}
    }
    
    default_json = json.dumps(default_params.get(model_type, {}), indent=2)
    hyperparameters_json = st.text_area(
        "Гиперпараметры",
        value=default_json,
        height=200
    )
    
    try:
        hyperparameters = json.loads(hyperparameters_json)
    except json.JSONDecodeError:
        st.error("Неверный формат JSON")
        hyperparameters = {}
    
    st.subheader("Загрузка датасета")
    uploaded_file = st.file_uploader("Выберите CSV файл с данными", type=['csv'])
    
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.dataframe(df.head())
        st.info(f"Размер датасета: {df.shape[0]} строк, {df.shape[1]} столбцов")
        
        if st.button("Обучить модель"):
            try:
                files = {'file': (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                data = {
                    'model_type': model_type,
                    'model_name': model_name,
                    'hyperparameters': json.dumps(hyperparameters)
                }
                
                with st.spinner("Обучение модели..."):
                    response = requests.post(
                        f"{API_BASE_URL}/models/train",
                        files=files,
                        data=data,
                        timeout=300
                    )
                    response.raise_for_status()
                
                st.success(f"Модель '{model_name}' успешно обучена!")
                st.json(response.json())
            except Exception as e:
                st.error(f"Ошибка обучения: {e}")
    
    st.divider()
    
    st.subheader("Переобучение модели")
    models_data, _ = make_request("GET", "/models")
    
    if models_data:
        existing_models = [m['name'] for m in models_data]
        retrain_model = st.selectbox("Выберите модель для переобучения", existing_models)
        
        retrain_hyperparams_json = st.text_area(
            "Новые гиперпараметры",
            value=json.dumps({}, indent=2),
            height=150,
            key="retrain_params"
        )
        
        retrain_file = st.file_uploader("Новый датасет", type=['csv'], key="retrain_file")
        
        if retrain_file and st.button("Переобучить"):
            try:
                retrain_hyperparams = json.loads(retrain_hyperparams_json)
                files = {'file': (retrain_file.name, retrain_file.getvalue(), retrain_file.type)}
                data = {'hyperparameters': json.dumps(retrain_hyperparams)}
                
                with st.spinner("Переобучение модели..."):
                    response = requests.post(
                        f"{API_BASE_URL}/models/{retrain_model}/retrain",
                        files=files,
                        data=data,
                        timeout=300
                    )
                    response.raise_for_status()
                
                st.success(f"Модель '{retrain_model}' успешно переобучена!")
            except Exception as e:
                st.error(f"Ошибка переобучения: {e}")


def main():
    st.set_page_config(
        page_title="MLOps HW1 Дашборд",
        page_icon="🤖",
        layout="wide"
    )
    
    st.title("MLOps HW1 - Управление моделями")
    
    tab1, tab2, tab3 = st.tabs(["Датасеты", "Инференс", "Обучение"])
    
    with tab1:
        datasets_tab()
    
    with tab2:
        inference_tab()
    
    with tab3:
        training_tab()


if __name__ == "__main__":
    main()
