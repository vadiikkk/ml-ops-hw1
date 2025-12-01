import os
import shutil
import glob

def clean():
    print("Очистка временных файлов...")
    
    for root, dirs, files in os.walk('.'):
        if '__pycache__' in dirs:
            pycache_path = os.path.join(root, '__pycache__')
            try:
                shutil.rmtree(pycache_path)
                print(f"Удалено: {pycache_path}")
            except Exception as e:
                print(f"Ошибка при удалении {pycache_path}: {e}")
    
    for pyc_file in glob.glob('**/*.pyc', recursive=True):
        try:
            os.remove(pyc_file)
            print(f"Удалено: {pyc_file}")
        except Exception as e:
            print(f"Ошибка при удалении {pyc_file}: {e}")
    
    for pyo_file in glob.glob('**/*.pyo', recursive=True):
        try:
            os.remove(pyo_file)
            print(f"Удалено: {pyo_file}")
        except Exception as e:
            print(f"Ошибка при удалении {pyo_file}: {e}")
    
    grpc_dir = 'grpc_generated'
    if os.path.exists(grpc_dir):
        for file in os.listdir(grpc_dir):
            if file.endswith('.py') and file != '__init__.py':
                file_path = os.path.join(grpc_dir, file)
                try:
                    os.remove(file_path)
                    print(f"Удалено: {file_path}")
                except Exception as e:
                    print(f"Ошибка при удалении {file_path}: {e}")
    
    print("Очистка завершена!")

if __name__ == '__main__':
    clean()
