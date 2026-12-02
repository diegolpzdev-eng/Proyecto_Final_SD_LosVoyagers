# cliente para mandar trabajos y ver como van
# python cliente.py enviar lineal '{"alpha": 0.1}'
# python cliente.py estado
import json
import os
import sys

import grpc

import entrenamiento_pb2 as pb
import entrenamiento_pb2_grpc as pb_grpc

COORDINADOR = os.environ.get("COORDINADOR", "coordinador:50051")


def main():
    stub = pb_grpc.CoordinadorStub(grpc.insecure_channel(COORDINADOR))
    if len(sys.argv) < 2:
        print("uso: cliente.py enviar <modelo> [config] | estado")
        return
    accion = sys.argv[1]
    if accion == "enviar":
        modelo = sys.argv[2]
        config = sys.argv[3] if len(sys.argv) > 3 else "{}"
        r = stub.EnviarTrabajo(pb.PeticionTrabajo(modelo=modelo, config_json=config, semilla=42))
        print(f"job_id: {r.job_id}  estado: {r.estado}")
    elif accion == "estado":
        r = stub.ConsultarEstado(pb.Consulta())
        for t in r.trabajos:
            print(f"{t.job_id}  {t.modelo:6}  {t.estado:10}  {t.nodo}  {t.metricas_json}")
    elif accion == "grid":
        # TODO: grid search
        print("todavia no esta")
    else:
        print("accion no valida")


if __name__ == "__main__":
    main()
