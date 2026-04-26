from fastapi import FastAPI, Response
import subprocess

app = FastAPI()

def get_gpu_metrics():
    cmd = [
        "nvidia-smi",
        "--query-gpu=utilization.gpu,temperature.gpu,memory.used,memory.total,power.draw",
        "--format=csv,noheader,nounits"
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    lines = result.stdout.strip().split("\n")

    metrics = []
    
    for i, line in enumerate(lines):
        util, temp, mem_used, mem_total, power = [x.strip() for x in line.split(",")]

        metrics.append(f'nvidia_smi_utilization_gpu{{gpu="{i}"}} {util}')
        metrics.append(f'nvidia_smi_temperature_gpu{{gpu="{i}"}} {temp}')
        metrics.append(f'nvidia_smi_memory_used_bytes{{gpu="{i}"}} {int(mem_used)*1024*1024}')
        metrics.append(f'nvidia_smi_memory_total_bytes{{gpu="{i}"}} {int(mem_total)*1024*1024}')
        metrics.append(f'nvidia_smi_power_draw_watts{{gpu="{i}"}} {power}')

    return "\n".join(metrics)


@app.get("/metrics")
def metrics():
    data = get_gpu_metrics()
    return Response(content=data, media_type="text/plain")
