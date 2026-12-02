# nodo (worker), le pide trabajo al coordinador y lo corre
import json
import os
import socket
import threading
import time

import grpc

import entrenamiento_pb2 as pb
import entrenamiento_pb2_grpc as pb_grpc
from pipelines import PIPELINES

COORDINADOR = os.environ.get("COORDINADOR", "coordinador:50051")
DIR_DATOS = os.environ.get("DIR_DATOS", "/datos")
NODO_ID = os.environ.get("NODO_ID") or socket.gethostname()
HB_SEG = 2


def latidos(stub):
    while True:
        try:
            stub.Heartbeat(pb.Latido(nodo_id=NODO_ID))
        except grpc.RpcError:
            print("no se pudo mandar el latido", flush=True)
        time.sleep(HB_SEG)


def main():
    canal = grpc.insecure_channel(COORDINADOR)
    stub = pb_grpc.CoordinadorStub(canal)
    stub.Registrar(pb.InfoNodo(nodo_id=NODO_ID))
    print(f"nodo {NODO_ID} registrado", flush=True)
    threading.Thread(target=latidos, args=(stub,), daemon=True).start()

    while True:
        asig = stub.PedirTrabajo(pb.SolicitudTrabajo(nodo_id=NODO_ID))
        if not asig.hay:
            time.sleep(1)
            continue
        print(f"corriendo {asig.job_id} ({asig.modelo})", flush=True)
        try:
            config = json.loads(asig.config_json)
            metricas, modelo = PIPELINES[asig.modelo].entrenar(config, asig.semilla, DIR_DATOS)
            # TODO: guardar el modelo en disco
            stub.ReportarResultado(pb.ResultadoNodo(job_id=asig.job_id, nodo_id=NODO_ID, ok=True,
                                                    metricas_json=json.dumps(metricas)))
        except Exception as e:
            stub.ReportarResultado(pb.ResultadoNodo(job_id=asig.job_id, nodo_id=NODO_ID, ok=False,
                                                    error=str(e)))


if __name__ == "__main__":
    main()
