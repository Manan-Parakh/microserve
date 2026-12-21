# MicroServe

An LLM inference engine built from scratch, for learning: continuous batching,
a paged KV cache, Triton/CUDA kernels, quantization, and an OpenAI-compatible API.

Built on a single RTX 5070 Laptop GPU (8 GB), following a 25-week roadmap in
[`docs/roadmap.pdf`](docs/roadmap.pdf).

**Layout:** code in `src/microserve/` (`engine/`, `server/`, `bench/`), tests in `tests/`,
design decisions in [`docs/adr/`](docs/adr/).

**Status:** Phase 1, project skeleton and tooling (Phase 0 machine setup is done;
see [`docs/setup.md`](docs/setup.md)).
