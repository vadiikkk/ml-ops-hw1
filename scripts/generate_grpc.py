import subprocess
import os
import sys

def generate_grpc_code():
    proto_dir = os.path.join(os.path.dirname(__file__), '..', 'grpc')
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'grpc_generated')
    
    os.makedirs(output_dir, exist_ok=True)
    
    proto_file = os.path.join(proto_dir, 'ml_service.proto')
    
    subprocess.run([
        sys.executable, '-m', 'grpc_tools.protoc',
        f'--proto_path={proto_dir}',
        f'--python_out={output_dir}',
        f'--grpc_python_out={output_dir}',
        proto_file
    ], check=True)
    
    print(f"Сгенерирован код gRPC в {output_dir}")

if __name__ == '__main__':
    generate_grpc_code()
