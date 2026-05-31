\# NCCL Collective Communication Benchmarks — 8× A100 SXM4 NVSwitch



Benchmark data, analysis scripts, and figures from an empirical study of NCCL collective communication performance on 8× NVIDIA A100 SXM4 80GB GPUs connected via NVSwitch.



The full paper and writeup is available at \[michael-olagbemiro.github.io](https://michael-olagbemiro.github.io)



\---



\## Hardware



| Component | Specification |

|-----------|--------------|

| GPU | 8× NVIDIA A100 SXM4 80GB |

| Interconnect | NVSwitch |

| NCCL | 2.30.4 |

| CUDA | 13.0 |

| nccl-tests | 2.18.3 |



\---



\## Reproducing the Results



\### 1. Requirements



```bash

pip install pandas matplotlib

```



\### 2. Build nccl-tests on your GPU machine



```bash

git clone https://github.com/NVIDIA/nccl-tests

cd nccl-tests

make MPI=0 -j$(nproc)

```



\### 3. Run benchmarks



```bash

\# Algorithm comparison

NCCL\_ALGO=Ring ./build/all\_reduce\_perf -b 8 -e 8G -f 2 -g 8 -c 0 > data/8x\_a100\_nvswitch/allreduce\_ring\_8g.txt

NCCL\_ALGO=Tree ./build/all\_reduce\_perf -b 8 -e 8G -f 2 -g 8 -c 0 > data/8x\_a100\_nvswitch/allreduce\_tree\_8g.txt

./build/all\_reduce\_perf -b 8 -e 8G -f 2 -g 8 -c 0 > data/8x\_a100\_nvswitch/allreduce\_auto\_8g.txt



\# Protocol comparison

NCCL\_PROTO=LL    ./build/all\_reduce\_perf -b 8 -e 8G -f 2 -g 8 -c 0 > data/8x\_a100\_nvswitch/allreduce\_ll\_8g.txt

NCCL\_PROTO=LL128 ./build/all\_reduce\_perf -b 8 -e 8G -f 2 -g 8 -c 0 > data/8x\_a100\_nvswitch/allreduce\_ll128\_8g.txt



\# Collective comparison

./build/all\_gather\_perf      -b 8 -e 8G -f 2 -g 8 -c 0 > data/8x\_a100\_nvswitch/allgather\_auto\_8g.txt

./build/reduce\_scatter\_perf  -b 8 -e 8G -f 2 -g 8 -c 0 > data/8x\_a100\_nvswitch/reducescatter\_auto\_8g.txt

```



\### 4. Generate figures



```bash

python scripts/plot\_8x\_final.py

```



Figures will be saved to the `figures/` directory.



\### 5. Extract threshold analysis



```bash

python scripts/find\_thresholds.py

```



Prints the precise crossover thresholds for algorithm and protocol selection.



\---



\## Results Summary



| Configuration | Peak Bus Bandwidth |

|--------------|-------------------|

| Ring | 232.0 GB/s |

| Tree | 183.9 GB/s |

| Auto | 232.8 GB/s |

| LL | 90.4 GB/s |

| LL128 | 172.0 GB/s |

| AllGather | 222.9 GB/s |

| ReduceScatter | 229.2 GB/s |



\---





