from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import docker
import os

app = FastAPI()
client = docker.from_env()

# Дозволяємо запити з вашого сайту на GitHub
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/create")
def create_samp_server(port: int, name: str = "Free SAMP Server"):
    container_name = f"samp_{port}"
    server_dir = f"/opt/samp_servers/{port}"
    os.makedirs(server_dir, exist_ok=True)

    # Генеруємо базовий server.cfg для кожного гравця
    config = f"""echo Executing Server Config...
lanmode 0
rcon_password changeme_{port}
maxplayers 50
port {port}
hostname {name}
gamemode0 grandlarc 1
announce 1
chatlogging 0
weburl https://sa-mp.com
onfoot_rate 40
incar_rate 40
weapon_rate 40
stream_distance 300.0
stream_rate 1000
maxnpc 0
logtimeformat [%H:%M:%S]
language Ukrainian
"""
    with open(f"{server_dir}/server.cfg", "w") as f:
        f.write(config)

    # Запускаємо контейнер SA-MP (образ з підтримкою x86 бібліотек)
    container = client.containers.run(
        "maddinat0r/samp-server:0.3.7-R2-1",
        name=container_name,
        detach=True,
        ports={f"{port}/udp": port},
        volumes={f"{server_dir}/server.cfg": {"bind": "/samp/server.cfg", "mode": "rw"}},
        mem_limit="512m",      # Ліміт оперативної пам'яті на 1 гравця
        cpu_period=100000,
        cpu_quota=50000        # Ліміт 50% одного ядра CPU
    )
    return {"status": "created", "port": port, "id": container.id}

@app.post("/start")
def start_server(port: int):
    client.containers.get(f"samp_{port}").start()
    return {"status": "started"}

@app.post("/stop")
def stop_server(port: int):
    client.containers.get(f"samp_{port}").stop()
    return {"status": "stopped"}

@app.post("/restart")
def restart_server(port: int):
    client.containers.get(f"samp_{port}").restart()
    return {"status": "restarted"}
