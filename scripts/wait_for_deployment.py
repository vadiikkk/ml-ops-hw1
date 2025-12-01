import subprocess
import sys
import time

def wait_for_deployment(namespace, deployment_name, timeout=120):
    cmd = [
        'kubectl', 'wait',
        '--for=condition=available',
        f'--timeout={timeout}s',
        f'deployment/{deployment_name}',
        '-n', namespace
    ]
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout + 10
        )
        if result.returncode == 0:
            print(f"✓ {deployment_name} готово")
            return True
        else:
            print(f"⚠ {deployment_name} может еще запускаться...")
            check_pods(namespace, deployment_name)
            return False
    except subprocess.TimeoutExpired:
        print(f"⚠ Таймаут ожидания для {deployment_name}")
        check_pods(namespace, deployment_name)
        return False
    except Exception as e:
        print(f"⚠ Ошибка проверки {deployment_name}: {e}")
        check_pods(namespace, deployment_name)
        return False

def check_pods(namespace, deployment_name):
    try:
        result = subprocess.run(
            ['kubectl', 'get', 'pods', '-n', namespace, '-l', f'app={deployment_name}', '-o', 'wide'],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(result.stdout)
    except:
        pass

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Использование: python wait_for_deployment.py <namespace> <deployment_name> [timeout]")
        sys.exit(1)
    
    namespace = sys.argv[1]
    deployment = sys.argv[2]
    timeout = int(sys.argv[3]) if len(sys.argv) > 3 else 120
    
    success = wait_for_deployment(namespace, deployment, timeout)
    sys.exit(0 if success else 1)
