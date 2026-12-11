"""Phase 0 sanity check: print versions, assert compute capability 12.0,
and time a matmul with CUDA events.

Run with:  uv run python scripts/hello_gpu.py
"""

import sys

import torch

EXPECTED_CAPABILITY = (12, 0)  # Blackwell consumer GPUs (RTX 50 series)
N = 4096                       # matrix size: N x N
WARMUP_ITERS = 5               # untimed runs, so one-time setup isn't measured
TIMED_ITERS = 50               # timed runs, averaged


def print_versions() -> None:
    """Print each layer of the stack, from Python down to the GPU."""
    print(f"Python        : {sys.version.split()[0]}")
    print(f"PyTorch       : {torch.__version__}")
    print(f"CUDA (torch)  : {torch.version.cuda}")        # CUDA runtime bundled in the wheel
    print(f"cuDNN         : {torch.backends.cudnn.version()}")
    print(f"GPU           : {torch.cuda.get_device_name(0)}")


def check_gpu() -> None:
    """Stop with a clear message if the GPU isn't the one we expect."""
    assert torch.cuda.is_available(), (
        "CUDA is not available: check the Windows NVIDIA driver and that torch came from the CUDA index"
    )
    capability = torch.cuda.get_device_capability(0)
    print(f"Compute cap.  : {capability[0]}.{capability[1]}")
    assert capability == EXPECTED_CAPABILITY, (
        f"Expected compute capability {EXPECTED_CAPABILITY}, got {capability}"
    )


def time_matmul() -> None:
    """Time an N x N fp16 matmul on the GPU using CUDA events."""
    a = torch.randn(N, N, device="cuda", dtype=torch.float16)
    b = torch.randn(N, N, device="cuda", dtype=torch.float16)

    # Warm-up: the first calls include one-time costs (cuBLAS setup, kernel selection).
    for _ in range(WARMUP_ITERS):
        a @ b
    torch.cuda.synchronize()  # wait for warm-up to finish before we start timing

    # CUDA events are timestamps recorded *on the GPU*, in order with its work.
    # A CPU timer (time.time) would only measure how long it took to queue the work.
    start = torch.cuda.Event(enable_timing=True)
    end = torch.cuda.Event(enable_timing=True)

    start.record()
    for _ in range(TIMED_ITERS):
        a @ b
    end.record()
    torch.cuda.synchronize()  # wait until the GPU reaches the `end` event

    ms_per_iter = start.elapsed_time(end) / TIMED_ITERS  # elapsed_time is in milliseconds
    flops = 2 * N**3                                     # N^3 multiply-adds, 2 ops each
    tflops = flops / (ms_per_iter / 1000) / 1e12

    print(f"Matmul        : {N}x{N} fp16, {ms_per_iter:.3f} ms/iter, {tflops:.1f} TFLOPS")


def main() -> None:
    print_versions()
    check_gpu()
    time_matmul()
    print("OK")


# This block runs only when the file is executed directly, not when it's imported.
if __name__ == "__main__":
    main()
