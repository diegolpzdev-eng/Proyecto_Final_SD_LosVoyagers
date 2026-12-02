# imagen del coordinador y el cliente
FROM python:3.11-slim

RUN pip install --no-cache-dir grpcio grpcio-tools

WORKDIR /app
COPY app/entrenamiento.proto app/comun.py app/coordinador.py app/cliente.py ./
RUN python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. entrenamiento.proto

CMD ["python", "coordinador.py"]
