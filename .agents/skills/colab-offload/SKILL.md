---
name: colab-offload
description: Evaluate or run Google Colab offloads for reproducible research, GPU or TPU experiments, and self-contained Linux builds or tests. Use when Colab is named or under consideration as a compute backend.
---

# Colab offload

## Choose the workload

- Use Colab for bounded jobs with a reproducible input and a small set of outputs. Good candidates include analysing public datasets, running simulations, reproducing notebooks, short accelerator experiments, and independent Linux builds or test shards.
- In Somewhere, use the repository's existing `sw offload run` or warm dev sandbox for routine builds and checks. Treat Colab as an opt-in backend for an independent Linux check or experiment. Use the designated environment for gates that need a daemon, a specific provider, privileged services, macOS, or stable performance baselines.
- Managed runtimes are temporary. Check the [Colab FAQ](https://research.google.com/colaboratory/faq.html), the account's current compute-unit balance and the requested hardware's availability when they affect the decision. Prefer CPU for CPU jobs. Size the VM for the workload and estimate units from its rate and total session lifetime, including setup and downloads.

## Run a job

1. Establish what source or data may go to Google Colab and how much time or compute the job can use. Use public, synthetic, or specifically approved inputs. Review the actual payload, including scripts and config. Use an allowlist or a reviewed archive of the selected commit. Keep credentials, local scratch files, and session state out of uploads and shared logs.
2. Check the installed CLI version and command help. Use Google's [CLI guide](https://github.com/googlecolab/google-colab-cli/blob/main/README.md) or `colab skill` for installation, authentication and flags. A verified CLI login signs the client in. The `colab auth` command grants credentials to code inside the VM.
3. Use a unique session name. Prefer `colab run` for a self-contained Python job whose results come back on stdout. Where notebooks, explicit uploads, or files to download are involved, use a named session and `colab exec`. Check the actual hardware and RAM after allocation when they matter. Use a private CLI state file per worker if sessions are run in parallel.
4. Bound the job and preserve its exit status. Collect the expected logs and artefacts before stopping its session. Record the input revision or dataset version, dependency versions, job command, hardware and completed checks. Ensure cleanup also runs on failure or cancellation, and verify the session is gone. If a client call times out, check session state before repeating an allocation or launch.
5. For long jobs, archived source, build caches, or benchmark evidence, read [Long jobs and build measurements](references/long-jobs.md).
