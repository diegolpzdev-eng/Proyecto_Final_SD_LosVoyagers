# Proyecto final SD - Los Voyagers

Servidor distribuido de pipelines de entrenamiento con gRPC y Docker. Entrena regresion lineal, MLP y CNN con nuScenes mini repartiendo los trabajos entre varios nodos.

## Como esta organizado

- app/coordinador.py: recibe los trabajos, los pone en una cola y se los da a los nodos cuando piden
- app/nodo.py: pide trabajo, lo entrena y regresa las metricas
- app/cliente.py: para mandar trabajos y ver el estado
- app/pipelines: lineal.py, mlp.py y cnn.py
- preparacion/preparar_datos.py: saca objetos.csv y recortes.npy de nuscenes

## Preparar los datos

Hay que tener nuscenes mini en la carpeta nuscenes y correr:

```
python preparacion/preparar_datos.py --nuscenes nuscenes --version v1.0-mini --salida datos
```

## Levantar el sistema

```
docker compose up -d --build --scale nodo=2
docker compose run --rm cliente python cliente.py enviar lineal '{"alpha": 0.1}'
docker compose run --rm cliente python cliente.py estado
```

## Pendiente

- grid search en el cliente
- terminar la cnn
- reasignar trabajos cuando se cae un nodo
- timeout y retry
- guardar el estado del coordinador en disco
- medicion de tiempos con 1, 2 y 4 nodos
- bitacora de experimentos
- diagrama de arquitectura
