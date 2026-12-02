# coordinador con la cola de trabajos
# el cliente le manda trabajos y los nodos le piden trabajo cuando estan libres
import json
import os
import threading
import time
from concurrent import futures

import grpc

import comun
import entrenamiento_pb2 as pb
import entrenamiento_pb2_grpc as pb_grpc

PUERTO = int(os.environ.get("PUERTO", 50051))
DIR_DATOS = os.environ.get("DIR_DATOS", "/datos")
HB_SEG = 2


class Coordinador(pb_grpc.CoordinadorServicer):
    def __init__(self):
        self.lock = threading.Lock()
        self.trabajos = {}   # job_id -> dict
        self.cola = []       # job_ids pendientes
        self.nodos = {}      # nodo_id -> ultimo latido
        self.version_datos = comun.leer_version_datos(DIR_DATOS)

    # cliente
    def EnviarTrabajo(self, req, ctx):
        try:
            config = comun.normalizar_config(req.modelo, json.loads(req.config_json or "{}"))
        except comun.ErrorConfig as e:
            ctx.abort(grpc.StatusCode.INVALID_ARGUMENT, str(e))
        job_id = comun.calcular_job_id(req.modelo, config, self.version_datos, req.semilla)
        with self.lock:
            if job_id in self.trabajos:
                # ya existia, no lo volvemos a meter
                return pb.RespuestaEnvio(job_id=job_id, estado=self.trabajos[job_id]["estado"])
            self.trabajos[job_id] = {"job_id": job_id, "modelo": req.modelo, "config": config,
                                     "semilla": req.semilla, "estado": "pendiente", "nodo": "",
                                     "metricas": {}}
            self.cola.append(job_id)
        print(f"nuevo trabajo {job_id} ({req.modelo})", flush=True)
        return pb.RespuestaEnvio(job_id=job_id, estado="pendiente")

    def ConsultarEstado(self, req, ctx):
        with self.lock:
            ids = req.job_ids or list(self.trabajos)
            lista = []
            for jid in ids:
                j = self.trabajos.get(jid)
                if j:
                    lista.append(pb.EstadoTrabajo(job_id=jid, modelo=j["modelo"], estado=j["estado"],
                                                  nodo=j["nodo"], metricas_json=json.dumps(j["metricas"])))
        return pb.ListaEstados(trabajos=lista)

    # nodos
    def Registrar(self, req, ctx):
        with self.lock:
            self.nodos[req.nodo_id] = time.time()
        print(f"se registro el nodo {req.nodo_id}", flush=True)
        return pb.Ack(ok=True)

    def Heartbeat(self, req, ctx):
        with self.lock:
            self.nodos[req.nodo_id] = time.time()
        return pb.Ack(ok=True)

    def PedirTrabajo(self, req, ctx):
        with self.lock:
            if not self.cola:
                return pb.Asignacion(hay=False)
            job_id = self.cola.pop(0)
            j = self.trabajos[job_id]
            j["estado"] = "corriendo"
            j["nodo"] = req.nodo_id
        print(f"trabajo {job_id} -> {req.nodo_id}", flush=True)
        return pb.Asignacion(hay=True, job_id=job_id, modelo=j["modelo"],
                             config_json=json.dumps(j["config"]), semilla=j["semilla"])

    def ReportarResultado(self, req, ctx):
        with self.lock:
            j = self.trabajos.get(req.job_id)
            if j is None:
                return pb.Ack(ok=False, mensaje="no existe")
            if req.ok:
                j["estado"] = "terminado"
                j["metricas"] = json.loads(req.metricas_json)
            else:
                j["estado"] = "fallido"
                print(f"trabajo {req.job_id} fallo: {req.error}", flush=True)
        print(f"resultado de {req.job_id} desde {req.nodo_id}", flush=True)
        return pb.Ack(ok=True)


def vigilar_nodos(coord):
    # revisa los latidos de los nodos
    # TODO: si un nodo se cae regresar sus trabajos a la cola
    while True:
        time.sleep(HB_SEG)
        with coord.lock:
            for nid, ultimo in coord.nodos.items():
                if time.time() - ultimo > HB_SEG * 3:
                    print(f"el nodo {nid} no manda latido", flush=True)


def main():
    coord = Coordinador()
    servidor = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    pb_grpc.add_CoordinadorServicer_to_server(coord, servidor)
    servidor.add_insecure_port(f"[::]:{PUERTO}")
    servidor.start()
    threading.Thread(target=vigilar_nodos, args=(coord,), daemon=True).start()
    print(f"coordinador escuchando en {PUERTO}, datos {coord.version_datos}", flush=True)
    servidor.wait_for_termination()


if __name__ == "__main__":
    main()
