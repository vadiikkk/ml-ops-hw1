import subprocess
import os
import sys
import platform

def setup_minikube_docker_env():
    try:
        shell = 'powershell' if platform.system() == 'Windows' else 'bash'
        result = subprocess.run(
            ['minikube', '-p', 'minikube', 'docker-env', '--shell', shell],
            capture_output=True,
            text=True,
            check=True
        )
        
        if platform.system() == 'Windows':
            lines = result.stdout.strip().split('\n')
            for line in lines:
                if '$env:' in line or 'export' in line:
                    if '$env:' in line:
                        parts = line.replace('$env:', '').strip().split('=', 1)
                        if len(parts) == 2:
                            key = parts[0].strip()
                            value = parts[1].strip().strip('"').strip("'")
                            os.environ[key] = value
                    elif 'export' in line:
                        parts = line.replace('export ', '').split('=', 1)
                        if len(parts) == 2:
                            key = parts[0].strip()
                            value = parts[1].strip().strip('"').strip("'")
                            os.environ[key] = value
        else:
            env_lines = result.stdout.strip().split('\n')
            for line in env_lines:
                if line.startswith('export '):
                    parts = line.replace('export ', '').split('=', 1)
                    if len(parts) == 2:
                        key = parts[0].strip()
                        value = parts[1].strip().strip('"').strip("'")
                        os.environ[key] = value
        
        print("Докер окружение настроено для Minikube")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Ошибка при настройке докер окружения для Minikube: {e}")
        return False
    except FileNotFoundError:
        print("Команда minikube не найдена. Убедитесь, что Minikube установлен и в PATH.")
        return False

if __name__ == '__main__':
    if setup_minikube_docker_env():
        sys.exit(0)
    else:
        sys.exit(1)
